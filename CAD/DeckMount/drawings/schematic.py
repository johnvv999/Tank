# Electrical schematic (no buck converter). Needs: pip install schemdraw.  python3 schematic.py ../images/48_schematic.png  (or .pdf)
import schemdraw, schemdraw.elements as elm
schemdraw.config(fontsize=11, lw=1.3)
P = elm.IcPin
TH = {"right": 0, "left": 180, "up": 90, "down": -90}
def tag(d, at, name, direction="right", L=1.2):
    l = d.add(elm.Line().at(at).length(L).theta(TH[direction]))
    d.add(elm.Tag(width=max(1.5, 0.19*len(name)+0.5)).at(l.end).theta(TH[direction]).label(name, fontsize=9.5))
def gnd(d, at, L=1.2):
    d.add(elm.Line().at(at).length(L).theta(180)); d.add(elm.Ground().theta(0))
def pins(left, right, top=()):
    out = []
    for side, lst in (("left", left), ("right", right), ("top", top)):
        n = len(lst)
        for i, (name, an) in enumerate(lst):
            if name is None: continue
            out.append(P(name, side=side, slot=f"{n - i}/{n}" if side != "top" else f"{i+1}/{n}", anchorname=an))
    return out
def label(d, xy, text, **k): d.add(elm.Label().at(xy).label(text, **k))

with schemdraw.Drawing(file=__import__("sys").argv[1] if len(__import__("sys").argv) > 1 else "48_schematic.png", dpi=150, show=False) as d:
    d.config(unit=2.5)
    # ---------- power source and rail
    bat = d.add(elm.Battery().up().at((0, 0)).reverse())
    label(d, (1.3, 1.2), "BT1  Ryobi 18 V pack\n(about 20.5 V full)\nvia the Power Wheels adapter", halign="left", fontsize=10)
    d.add(elm.Line().up().length(4).at(bat.end))
    d.add(elm.Switch().right().label("SW1  rocker\non the adapter"))
    d.add(elm.Fuse().right().label("F1  20 A\n(fuse holder)"))
    d.add(elm.Line().right().length(1)); n1 = d.add(elm.Dot())
    d.add(elm.Line().right().length(16)); n2 = d.add(elm.Dot())
    d.add(elm.Line().right().length(1)); rail_end = d.here
    label(d, (n1.center[0] + 3, n1.center[1] + 0.5), "+18V_SW", color="#c02020", fontsize=10)
    d.add(elm.Line().down().length(1.0).at(bat.start)); d.add(elm.Ground())

    # ---------- IBT-2 drivers
    L_IBT = [("B+", "BP"), ("B-", "BM"), (None, None), ("VCC", "VCC"), ("GND", "LG"), ("R_EN", "REN"), ("L_EN", "LEN"), ("RPWM", "RPWM"), ("LPWM", "LPWM"), ("R_IS", "RIS"), ("L_IS", "LIS")]
    R_IBT = [("M+", "MP"), ("M-", "MM")] + [(None, None)] * 9
    def ibt(x, y, ref):
        ic = d.add(elm.Ic(pins=pins(L_IBT, R_IBT), size=(4, 11), pinspacing=1, edgepadW=0.5).theta(0).at((x, y)).anchor("BP"))
        label(d, (x + 2.6, y + 1.2), ref, fontsize=10.5)
        return ic
    X = 30
    u2 = ibt(X, rail_end[1], "U2  IBT-2 (BTS7960)\nsketch LEFT_* pins")
    d.add(elm.Line().at(rail_end).to(u2.absanchors["BP"]))
    u3 = ibt(X, rail_end[1] - 15, "U3  IBT-2 (BTS7960)\nsketch RIGHT_* pins")
    d.add(elm.Wire("|-").at(n2.center).to(u3.absanchors["BP"]))
    for u, pr, mref in ((u2, "LEFT", "M1  drive motor, now on\nthe tank's RIGHT side"), (u3, "RIGHT", "M2  drive motor, now on\nthe tank's LEFT side")):
        gnd(d, u.absanchors["BM"], 1.5)
        for p in ("VCC", "REN", "LEN"): tag(d, u.absanchors[p], "+5V", "left", 1.5)
        gnd(d, u.absanchors["LG"], 1.5)
        tag(d, u.absanchors["RPWM"], pr + "_RPWM", "left", 1.5)
        tag(d, u.absanchors["LPWM"], pr + "_LPWM", "left", 1.5)
        d.add(elm.NoConnect().at(u.absanchors["RIS"])); d.add(elm.NoConnect().at(u.absanchors["LIS"]))
        a, b = u.absanchors["MP"], u.absanchors["MM"]
        mx = a[0] + 2.5
        d.add(elm.Line().at(a).to((mx, a[1] + 1)) if False else elm.Wire("-|").at(a).to((mx, a[1] + 0)))
        m = d.add(elm.Motor().at((mx, a[1])).to((mx, b[1] - 2)))
        d.add(elm.Wire("-|").at(b).to((mx - 1.2, b[1])))
        d.add(elm.Wire("|-").at((mx - 1.2, b[1])).to(m.end))
        label(d, (mx + 0.8, (a[1] + b[1] - 2) / 2), mref, halign="left", fontsize=10)

    # ---------- UNO
    L_UNO = [("VIN", "VIN"), ("GND", "G1"), (None, None), ("5V", "V5"), ("GND", "G2")]
    R_UNO = [("D5", "D5"), ("D6", "D6"), ("D9", "D9"), ("D10", "D10"), ("D0 / RX1", "RX1"), ("D1 / TX1", "TX1"), ("D3", "D3")]
    uno = d.add(elm.Ic(pins=pins(L_UNO, R_UNO, [("USB-C", "USB")]), size=(5, 8), pinspacing=1, edgepadW=0.5).theta(0).at((9, -9)).anchor("VIN"))
    label(d, (11.5, -16.4), "U1  Arduino UNO R4 WiFi", fontsize=10.5)
    f2 = d.add(elm.Fuse().down().at(n1.center).label("F2  1 A", loc="bot"))
    d.add(elm.Wire("|-").at(f2.end).to(uno.absanchors["VIN"]))
    label(d, (n1.center[0] + 0.4, -6.0), "VIN accepts 6 to 24 V", halign="left", fontsize=9, color="#555")
    gnd(d, uno.absanchors["G1"]); gnd(d, uno.absanchors["G2"])
    tag(d, uno.absanchors["V5"], "+5V", "left", 2.5)
    d.add(elm.Line().up().length(0.8).at(uno.absanchors["USB"]))
    label(d, (uno.absanchors["USB"][0], uno.absanchors["USB"][1] + 1.1), "USB: to PC, programming only", fontsize=9)
    for p, n in (("D5", "LEFT_RPWM"), ("D6", "LEFT_LPWM"), ("D9", "RIGHT_RPWM"), ("D10", "RIGHT_LPWM"), ("RX1", "GPS_TX")):
        tag(d, uno.absanchors[p], n, "right", 1.5)
    d.add(elm.NoConnect().at(uno.absanchors["TX1"]))
    tag(d, uno.absanchors["D3"], "SERVO_SIG", "right", 1.5)

    # ---------- GPS
    L_G = [("5V", "V5"), ("GND", "G"), ("TX", "TX"), ("RX", "RX")]
    gps = d.add(elm.Ic(pins=pins(L_G, [("ANT", "ANT")]), size=(4, 4.5), pinspacing=1, edgepadW=0.5).theta(0).at((27, -25)).anchor("V5"))
    label(d, (29, -29.2), "U4  SparkFun GPS-RTK2 (u-blox ZED-F9P)", fontsize=10.5)
    tag(d, gps.absanchors["V5"], "+5V", "left", 1.5); gnd(d, gps.absanchors["G"], 1.5)
    tag(d, gps.absanchors["TX"], "GPS_TX", "left", 1.5)
    d.add(elm.NoConnect().at(gps.absanchors["RX"]))
    d.add(elm.Line().right().length(1.5).at(gps.absanchors["ANT"])); d.add(elm.Antenna())
    label(d, (gps.absanchors["ANT"][0] + 2.3, gps.absanchors["ANT"][1] + 2.2), "GNSS antenna\n(antenna pod, coax)", halign="left", fontsize=9.5)

    # ---------- optional hitch servo
    sv = d.add(elm.Ic(pins=pins([("SIG", "SIG"), ("V+", "VP"), ("GND", "G")], []), size=(3.5, 3.5), pinspacing=1, edgepadW=0.5, ls="--").theta(0).at((9, -25)).anchor("SIG"))
    label(d, (10.75, -28.6), "M3  DS3235 hitch servo (optional,\nnot in the sketch yet)", fontsize=10)
    tag(d, sv.absanchors["SIG"], "SERVO_SIG", "left", 1.5)
    d.add(elm.Line().left().length(1.5).at(sv.absanchors["VP"])); d.add(elm.Label().label("6 to 7.4 V from its own\nBEC on +18V_SW", loc="left", fontsize=9))
    gnd(d, sv.absanchors["G"], 1.5)

    # ---------- title and notes
    label(d, (0, 9.5), "RC tank: electrical schematic (no buck converter)   2026-12-23", halign="left", fontsize=15)
    label(d, (0, -31), "Notes\n"
          "1. All grounds are common. Run each GND back to the battery negative (star point), not chained board to board.\n"
          "2. The UNO's VIN is fed straight from +18V_SW through its own 1 A fuse (F2), tapped after F1.\n"
          "3. +5V comes from the UNO's 5 V pin. It feeds the IBT-2 logic (VCC, R_EN, L_EN) and the GPS board. Never put 18 V on these.\n"
          "4. Pin numbers are from the live sketch (TankArduino.ino). MOTORS_AT_REAR = true swaps sides and directions in software,\n"
          "    so U2 (pins 5/6) now drives the motor on the tank's right side, and U3 (pins 9/10) the left one.\n"
          "5. Motor PWM is capped in the sketch (MOTOR_PWM_LIMIT = 153, about 12 V) because the motors are rated 7 to 15 V.\n"
          "6. R_IS / L_IS (current sense), UNO TX1 and GPS RX are not connected. Same-named tags are the same wire.",
          halign="left", valign="top", fontsize=10)
