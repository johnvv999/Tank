// ============================================================
//  TankCoPilot.ino
//  Dual-motor RC tank · Arduino UNO R4 WiFi
//  IBT-2 x2 (differential drive) + ZED-F9P RTK GPS (NMEA)
//
//  Commands: plain-text TCP, port 9000 — "L<val> R<val>\n"
//    (matches Android/app/.../TankWifiClient.kt + TankViewModel.kt)
//  Telemetry: JSON-over-UDP, port 5005 — sent to whichever
//    device is currently connected via TCP (not read by the
//    app today, but available for future use)
//
//  WiFi: board hosts its own access point.
//    Values below MUST match Android/app/.../Config.kt
// ============================================================

#include <WiFiS3.h>
#include <WiFiUdp.h>

// ── WiFi credentials (access point) ──────────────────────────
const char* AP_SSID     = "TankAP";
const char* AP_PASSWORD = "tankdrive";        // WPA2 requires 8+ characters
IPAddress   AP_IP(192, 168, 4, 1);            // matches Config.TANK_HOST

// ── TCP command server ───────────────────────────────────────
const uint16_t CMD_PORT = 9000;               // matches Config.TANK_PORT
WiFiServer cmdServer(CMD_PORT);
WiFiClient cmdClient;

char    lineBuf[64];
uint8_t lineIdx = 0;

// ── UDP telemetry (optional; sent to the connected TCP client) ─
const uint16_t PORT_TELEM = 5005;
WiFiUDP   telemUdp;
IPAddress remoteIP;
bool      remoteKnown = false;

// ── IBT-2 pin assignments ────────────────────────────────────
//   Each IBT-2 needs RPWM + LPWM.
//   R_EN / L_EN are wired HIGH (always enabled).
//
//   Left track
const uint8_t LEFT_RPWM  = 5;   // forward PWM
const uint8_t LEFT_LPWM  = 6;   // reverse PWM
//   Right track
const uint8_t RIGHT_RPWM = 9;   // forward PWM
const uint8_t RIGHT_LPWM = 10;  // reverse PWM

// ── Deck turned round on the chassis (2026-11-28) ────────────
//   The deck now sits with the drive motors at the REAR.  The motor
//   wiring was left as it was, so the motor on the LEFT/RIGHT pins
//   above is now on the opposite side and turns the other way.
//   true  = swap sides and reverse both motors in software (no rewiring)
//   false = original layout (motors at the front), or after rewiring
const bool MOTORS_AT_REAR = true;

// ── Motor limits ─────────────────────────────────────────────
const uint8_t PWM_MIN   = 0;
const uint8_t PWM_MAX   = 255;
const uint8_t PWM_DEADBAND = 10;  // below this → coast

// ── Motor power cap (battery vs motor voltage) ───────────────
//   The tank runs on a Ryobi 18 V pack (~20 V fully charged), but the
//   chassis DC motors (unmarked) are rated 7-15 V. The IBT-2 passes the
//   battery voltage straight through, so the average motor voltage is
//   roughly battery V x (PWM / 255). Capping PWM at 153 gives ~12 V from
//   a full 20 V pack (~11 V at the 18 V nominal), the middle of the
//   motors' range, leaving headroom below their 15 V maximum.
//
//   The full command range from the app (-255..+255) is SCALED into
//   -MOTOR_PWM_LIMIT..+MOTOR_PWM_LIMIT, so the whole joystick travel
//   still gives smooth control; full stick = the cap, not a clip.
//
//   To change the cap, edit MOTOR_PWM_LIMIT (1..255):
//     190 = ~75 %  (~15 V from 20 V)  <- motors' max rating, don't exceed
//     178 = ~70 %  (~14 V from 20 V)  more speed, still inside rating
//     153 = ~60 %  (~12 V from 20 V)  <- default
//     128 = ~50 %  (~10 V from 20 V)
//     255 = no cap (full ~20 V, above the motors' 15 V rating)
const uint8_t MOTOR_PWM_LIMIT = 153;
static_assert(MOTOR_PWM_LIMIT > 0 && MOTOR_PWM_LIMIT <= 255,
              "MOTOR_PWM_LIMIT must be 1..255");

// ── Safety watchdog ──────────────────────────────────────────
const uint32_t CMD_TIMEOUT_MS = 500;   // stop if no command for 500 ms
uint32_t lastCmdMs = 0;

// ── GPS / NMEA ───────────────────────────────────────────────
//   ZED-F9P TX → Arduino RX1 (Serial1)
//   Default baud 38400 for ZED-F9P; change to match u-center config
const uint32_t GPS_BAUD = 38400;

struct GpsState {
  double   lat       = 0.0;
  double   lon       = 0.0;
  double   altM      = 0.0;
  float    hdop      = 99.9f;
  float    speedKnots = 0.0f;
  float    courseDeg  = 0.0f;
  uint8_t  fixQuality = 0;   // 0=none,1=GPS,2=DGPS,4=RTK-fixed,5=RTK-float
  uint8_t  satellites = 0;
  bool     valid     = false;
  char     utcTime[12] = "";   // hhmmss.ss
} gps;

// ── Buffers ───────────────────────────────────────────────────
char nmeaBuf[128];
uint8_t nmeaIdx = 0;

// ── Telemetry interval ────────────────────────────────────────
const uint32_t TELEM_INTERVAL_MS = 100;
uint32_t lastTelemMs = 0;

// ── Motor state ───────────────────────────────────────────────
int16_t leftSpeed  = 0;   // -255 … +255
int16_t rightSpeed = 0;

// ============================================================
//  Setup
// ============================================================
void setup() {
  Serial.begin(115200);
  Serial1.begin(GPS_BAUD);   // ZED-F9P

  // IBT-2 pins
  pinMode(LEFT_RPWM,  OUTPUT);
  pinMode(LEFT_LPWM,  OUTPUT);
  pinMode(RIGHT_RPWM, OUTPUT);
  pinMode(RIGHT_LPWM, OUTPUT);
  motorsStop();

  // WiFi — host our own access point, matching Config.kt on the app side
  WiFi.config(AP_IP);
  Serial.print("Starting access point: ");
  Serial.println(AP_SSID);
  int apStatus = WiFi.beginAP(AP_SSID, AP_PASSWORD);
  if (apStatus != WL_AP_LISTENING) {
    Serial.println("Failed to start access point! Halting.");
    while (true) delay(1000);
  }
  delay(1000);   // give the AP a moment to come fully online

  Serial.print("AP IP address: ");
  Serial.println(WiFi.localIP());

  cmdServer.begin();
  telemUdp.begin(PORT_TELEM);

  Serial.print("TankCoPilot ready — connect to WiFi \"");
  Serial.print(AP_SSID);
  Serial.print("\", then TCP to ");
  Serial.print(WiFi.localIP());
  Serial.print(":");
  Serial.println(CMD_PORT);
}

// ============================================================
//  Loop
// ============================================================
void loop() {
  readGps();
  acceptClient();
  readTcpCommands();
  checkWatchdog();

  if (millis() - lastTelemMs >= TELEM_INTERVAL_MS) {
    sendTelemetry();
    lastTelemMs = millis();
  }
}

// ============================================================
//  Motor control
// ============================================================

// speed: -255 (full reverse) … 0 (stop) … +255 (full forward)
void setLeftMotor(int16_t speed) {
  leftSpeed = constrain(speed, -PWM_MAX, PWM_MAX);
  if (MOTORS_AT_REAR) applyIBT2(RIGHT_RPWM, RIGHT_LPWM, -leftSpeed);
  else                applyIBT2(LEFT_RPWM,  LEFT_LPWM,  leftSpeed);
}

void setRightMotor(int16_t speed) {
  rightSpeed = constrain(speed, -PWM_MAX, PWM_MAX);
  if (MOTORS_AT_REAR) applyIBT2(LEFT_RPWM,  LEFT_LPWM,  -rightSpeed);
  else                applyIBT2(RIGHT_RPWM, RIGHT_LPWM, rightSpeed);
}

// Scale a commanded speed (-255..255) into -MOTOR_PWM_LIMIT..MOTOR_PWM_LIMIT.
int16_t scaleToMotorLimit(int16_t speed) {
  return (int16_t)(((int32_t)speed * MOTOR_PWM_LIMIT) / PWM_MAX);
}

// speed is the commanded value (-255..255); the deadband is checked on
// the command, then the value is scaled down to the motor power cap.
void applyIBT2(uint8_t rpwm, uint8_t lpwm, int16_t speed) {
  if (abs(speed) < PWM_DEADBAND) {
    analogWrite(rpwm, 0);
    analogWrite(lpwm, 0);
    return;
  }
  int16_t out = scaleToMotorLimit(speed);
  if (out > 0) {
    analogWrite(rpwm, (uint8_t)out);
    analogWrite(lpwm, 0);
  } else {
    analogWrite(rpwm, 0);
    analogWrite(lpwm, (uint8_t)(-out));
  }
}

void motorsStop() {
  applyIBT2(LEFT_RPWM,  LEFT_LPWM,  0);
  applyIBT2(RIGHT_RPWM, RIGHT_LPWM, 0);
  leftSpeed = 0;
  rightSpeed = 0;
}

// ============================================================
//  Client connection management
// ============================================================
void acceptClient() {
  // Drop a client that has disconnected
  if (cmdClient && !cmdClient.connected()) {
    Serial.println("Client disconnected");
    motorsStop();
    cmdClient.stop();
  }

  if (!cmdClient || !cmdClient.connected()) {
    WiFiClient newClient = cmdServer.available();
    if (newClient) {
      cmdClient   = newClient;
      remoteIP    = cmdClient.remoteIP();
      remoteKnown = true;
      lastCmdMs   = millis();
      lineIdx     = 0;
      Serial.print("Client connected: ");
      Serial.println(remoteIP);
    }
  }
}

// ============================================================
//  Safety watchdog
// ============================================================
void checkWatchdog() {
  if (millis() - lastCmdMs > CMD_TIMEOUT_MS) {
    motorsStop();
  }
}

// ============================================================
//  TCP command parsing
//
//  Expected line format (matches TankViewModel.kt / formatTankCommand):
//    "L<val> R<val>\n"   e.g.  "L0 R0\n"  or  "L-180 R220\n"
//  <val> is a signed raw PWM value in range -255..255 — the app's
//  Min/Max speed settings are PWM values directly (see TankViewModel.kt's
//  speedMin/speedMax). Here it is only clamped; applyIBT2() then scales
//  it down to MOTOR_PWM_LIMIT for the 18 V battery.
// ============================================================
void readTcpCommands() {
  if (!cmdClient || !cmdClient.connected()) return;

  while (cmdClient.available()) {
    char c = (char)cmdClient.read();

    if (c == '\n' || c == '\r') {
      if (lineIdx > 0) {
        lineBuf[lineIdx] = '\0';
        parseCommandLine(lineBuf);
        lineIdx = 0;
      }
      continue;
    }

    if (lineIdx < sizeof(lineBuf) - 1) {
      lineBuf[lineIdx++] = c;
    } else {
      lineIdx = 0;   // overflow — discard malformed line
    }
  }
}

void parseCommandLine(const char* line) {
  Serial.print("RX: [");
  Serial.print(line);
  Serial.println("]");

  const char* lp = strchr(line, 'L');
  const char* rp = strchr(line, 'R');
  if (!lp || !rp) {
    Serial.println("  -> malformed, ignored");
    return;
  }

  // The app's Min/Max speed settings are raw PWM values directly (see
  // TankViewModel.kt's speedMin/speedMax, defaults 30-250), so the L/R
  // values received here are already in PWM units. Parse and hand off to
  // the motors, which clamp to ±255 (setLeftMotor/setRightMotor) and then
  // scale down to MOTOR_PWM_LIMIT (applyIBT2).
  int16_t l = (int16_t)atoi(lp + 1);
  int16_t r = (int16_t)atoi(rp + 1);

  setLeftMotor(l);
  setRightMotor(r);
  lastCmdMs = millis();
}

// ============================================================
//  Telemetry sender  (JSON → UDP port 5005)
// ============================================================
void sendTelemetry() {
  if (!remoteKnown) return;

  char buf[320];
  snprintf(buf, sizeof(buf),
    "{\"type\":\"TELEM\","
    "\"lat\":%.8f,"
    "\"lon\":%.8f,"
    "\"alt\":%.2f,"
    "\"fix\":%u,"
    "\"sats\":%u,"
    "\"hdop\":%.1f,"
    "\"spd\":%.2f,"
    "\"cog\":%.1f,"
    "\"utc\":\"%s\","
    "\"leftPWM\":%d,"
    "\"rightPWM\":%d}",
    gps.lat, gps.lon, gps.altM,
    gps.fixQuality, gps.satellites, gps.hdop,
    gps.speedKnots, gps.courseDeg, gps.utcTime,
    leftSpeed, rightSpeed
  );

  telemUdp.beginPacket(remoteIP, PORT_TELEM);
  telemUdp.write((uint8_t*)buf, strlen(buf));
  telemUdp.endPacket();
}

// ============================================================
//  GPS / NMEA parser (ZED-F9P via Serial1)
//
//  Sentences parsed:
//    $GNGGA  – position, fix quality, HDOP, altitude
//    $GNRMC  – position, speed, course, date
//  ZED-F9P outputs GN-prefix talker for combined constellations.
// ============================================================
void readGps() {
  while (Serial1.available()) {
    char c = (char)Serial1.read();

    // NOTE: these must be `continue`, not `return`. `return` left the
    // rest of Serial1's buffer unread until the next loop() pass, which
    // can overflow the UART buffer at 38400 baud while WiFi is busy.
    if (c == '$') {
      nmeaIdx = 0;
      nmeaBuf[nmeaIdx++] = c;
      continue;
    }

    if (nmeaIdx == 0) continue;   // waiting for start

    if (c == '\r') continue;      // skip CR

    if (c == '\n') {
      nmeaBuf[nmeaIdx] = '\0';
      parseNmeaSentence(nmeaBuf);
      nmeaIdx = 0;
      continue;
    }

    if (nmeaIdx < (uint8_t)(sizeof(nmeaBuf) - 1)) {
      nmeaBuf[nmeaIdx++] = c;
    } else {
      nmeaIdx = 0;   // overflow – discard
    }
  }
}

void parseNmeaSentence(const char* s) {
  if (!nmeaChecksum(s)) return;

  if (strncmp(s + 1, "GNGGA", 5) == 0 ||
      strncmp(s + 1, "GPGGA", 5) == 0) {
    parseGGA(s);
  } else if (strncmp(s + 1, "GNRMC", 5) == 0 ||
             strncmp(s + 1, "GPRMC", 5) == 0) {
    parseRMC(s);
  }
}

// ── GGA: $GNGGA,hhmmss.ss,lat,N,lon,E,fix,sats,hdop,alt,M,...*cs
void parseGGA(const char* s) {
  char fields[15][20];
  splitNmea(s, fields, 15);

  strncpy(gps.utcTime, fields[1], sizeof(gps.utcTime) - 1);
  gps.lat        = nmeaLatLon(fields[2], fields[3]);
  gps.lon        = nmeaLatLon(fields[4], fields[5]);
  gps.fixQuality = (uint8_t)atoi(fields[6]);
  gps.satellites = (uint8_t)atoi(fields[7]);
  gps.hdop       = atof(fields[8]);
  gps.altM       = atof(fields[9]);
  gps.valid      = (gps.fixQuality > 0);
}

// ── RMC: $GNRMC,hhmmss.ss,A,lat,N,lon,E,spd,cog,date,...*cs
void parseRMC(const char* s) {
  char fields[13][20];
  splitNmea(s, fields, 13);

  if (fields[2][0] != 'A') return;   // not Active
  gps.speedKnots = atof(fields[7]);
  gps.courseDeg  = atof(fields[8]);
}

// ── Convert NMEA ddmm.mmmm to decimal degrees
double nmeaLatLon(const char* val, const char* dir) {
  if (val[0] == '\0') return 0.0;
  double raw = atof(val);
  int deg  = (int)(raw / 100);
  double min = raw - deg * 100.0;
  double dd = deg + min / 60.0;
  if (dir[0] == 'S' || dir[0] == 'W') dd = -dd;
  return dd;
}

// ── Verify NMEA checksum  ($....*XY format)
bool nmeaChecksum(const char* s) {
  if (s[0] != '$') return false;
  const char* star = strchr(s, '*');
  if (!star || strlen(star) < 3) return false;

  uint8_t calc = 0;
  for (const char* p = s + 1; p < star; p++) calc ^= (uint8_t)*p;

  char hexCs[3] = { star[1], star[2], '\0' };
  uint8_t recv  = (uint8_t)strtol(hexCs, nullptr, 16);
  return calc == recv;
}

// ── Split comma-separated NMEA sentence into fields[]
void splitNmea(const char* s, char fields[][20], uint8_t maxFields) {
  uint8_t fi = 0;
  uint8_t ci = 0;
  const char* p = s;
  while (*p && fi < maxFields) {
    if (*p == ',' || *p == '*') {
      fields[fi][ci] = '\0';
      fi++;
      ci = 0;
    } else if (ci < 19) {
      fields[fi][ci++] = *p;
    }
    p++;
  }
  if (fi < maxFields) fields[fi][ci] = '\0';
  for (uint8_t i = fi + 1; i < maxFields; i++) fields[i][0] = '\0';
}
