#!/usr/bin/env python3
"""Build the A330 Voyager sound patch from the original files.

Reads (never changes) your installed originals:
  --aek       AEK sound.xml        (xAEKSND_A330/SimObjects/Airplanes/microsoft-a330/common/sound/sound.xml)
  --voyager   Nattani A330_VOYAGER (nattani-a330-voyager/SimObjects/Airplanes/A330_VOYAGER)
  --headwind  Headwind A339X templates (headwindsim-aircraft-a330-900/ModelBehaviorDefs/A339X)
Writes the patched files into --out (the mod folder), next to its manifest and _setup.

Every change is listed in CHANGES.md. Python 3.8+, standard library only.
"""
import argparse, glob, os, re

# ---------------------------------------------------------------------------
# 1. A330 variables -> Voyager variables
#    (*) = name confirmed in the Voyager's own original sound.xml or model files
# ---------------------------------------------------------------------------
LVAR = {
    "INI_BATTERY_ON": "A32NX_ELEC_DC_BAT_BUS_IS_POWERED",                      # *
    "INI_ELEC_AC_ESS_SHED_BUS_IS_POWERED": "A32NX_ELEC_AC_1_BUS_IS_POWERED",   # *
    "INI_GEN_EXT_B_ONLINE": "A32NX_ELEC_CONTACTOR_3XG_IS_CLOSED",             # *
    "INI_PACK1_PERCENT": "A32NX_COND_PACK_FLOW_VALVE_1_IS_OPEN",              # *
    "INI_PACK2_PERCENT": "A32NX_COND_PACK_FLOW_VALVE_2_IS_OPEN",              # *
    "INI_GEAR_HANDLE_STATUS": "A32NX_GEAR_HANDLE_POSITION",                   # *
    "INI_GEAR1_POSITION": "A32NX_GEAR_CENTER_POSITION",                       # *
    "INI_LANDING_GEAR1_DOOR_RATIO": "A32NX_GEAR_DOOR_CENTER_POSITION",        # *
    "FLAPS_IN_TRANSIT": "A32NX_IS_FLAPS_MOVING",                              # *
    "INI_SPOILERS_ARMED": "A32NX_SPOILERS_ARMED",                             # *
    "INI_SPOILERS_HANDLE_POSITION": "A32NX_SPOILERS_HANDLE_POSITION",         # *
    "INI_3D_THROTTLE_LEVER_POSITION_1": "A32NX_3D_THROTTLE_LEVER_POSITION_1", # *
    "INI_3D_THROTTLE_LEVER_POSITION_2": "A32NX_3D_THROTTLE_LEVER_POSITION_2", # *
    "INI_3D_THROTTLE_LEVER_POSITION_1_ANIMATION": "A32NX_3D_THROTTLE_LEVER_POSITION_1",
    "INI_3D_THROTTLE_LEVER_POSITION_2_ANIMATION": "A32NX_3D_THROTTLE_LEVER_POSITION_2",
    "INI_MASTER_WARNING_ACTIVE": "A32NX_FWC_CRC",                             # *
    "INI_MASTER_CAUTION_SOUND": "A32NX_FWC_SC",                               # *
    "INI_AUTOPILOT_DISCONNECT_SOUND": "A32NX_FWC_CAVALRY_CHARGE",             # *
    "INI_ALTITUDE_ALERT_SOUND": "A32NX_FWC_CCHORD",                           # *
    "INI_V1_CALLOUT": "A32NX_AUDIO_V1_CALLOUT",                               # *
    "INI_STALL_HORN_SOUND": "A32NX_AUDIO_STALL_WARNING",                      # *
    "INI_APU_N1": "A32NX_APU_N_RAW",                                          # *
    "__BRK_FANISPRESSED": "A32NX_BRAKE_FAN_LEFT_RUNNING",                     # *
    "INI_NO_SMOKING_SWITCH": "A32NX_NO_SMOKING_MEMO",                         # *
    "INI_CALL_ALL_BUTTON": "PUSH_OVHD_CALLS_ALL",                             # *
    "INI_CALL_FWD_BUTTON": "PUSH_OVHD_CALLS_FWD",                             # *
    "INI_CALL_AFT_BUTTON": "PUSH_OVHD_CALLS_AFT",                             # *
    "INI_APU_START_BUTTON": "A32NX_OVHD_APU_START_PB_IS_ON",                  # standard FBW name, unconfirmed
    "INI_APU_FIRE_TEST": "A32NX_FIRE_TEST_APU",                               # standard FBW name, unconfirmed
}
SIMVAR = {  # A330 L:var -> sim variable (name, units, index)
    "INI_ENGINE_RR": ("ENGINE TYPE", "NUMBER", "0"),       # constant 1 = Rolls-Royce layers on
    "INI_ENGINE1_N1_ANIM": ("TURB ENG N1", "PERCENT", "1"),
    "INI_ENGINE2_N1_ANIM": ("TURB ENG N1", "PERCENT", "2"),
    "INI_REVERSE_PERCENTAGE_ENG1": ("TURB ENG REVERSE NOZZLE PERCENT", "PERCENT", "1"),
    "INI_REVERSE_PERCENTAGE_ENG2": ("TURB ENG REVERSE NOZZLE PERCENT", "PERCENT", "2"),
    "INI_SEATBELTS_SWITCH": ("CABIN SEATBELTS ALERT SWITCH", "BOOL", "0"),
    "INI_GPU_AVAIL": ("EXTERNAL POWER AVAILABLE", "BOOL", "1"),
}
NODES = {  # A330 model parts -> Voyager model parts
    "PEDESTALLIGHT": "PEDALS_LEFT",
    "LEVER_THROTTLE": "LEVER_THROTTLE_1",
    "APU_Door": "LIGHT_ASOBO_NavigationTailRight",
    "A330_GE_N1_LEFT": "N1_1_anim", "A330_RR_N1_LEFT": "N1_1_anim",
    "A330_GE_N1_RIGHT": "N1_2_anim", "A330_RR_N1_RIGHT": "N1_2_anim",
}
TAIL = "LIGHT_ASOBO_NavigationTailRight"

# Voyager TOGA N1 83.6 / N2 103.3 -> A330 TOGA N1 90.0 / N2 95.0
N1_SCALE, N2_SCALE = "1.0766", "0.9197"

# Headwind cockpit sound names -> A330/AEK sounds. dict = by slot ("1" press/on, "2" release/off, "" single)
CLICKS = {
    "lswitch": "overheadswitch",
    "mpb1on": "overheadbutton", "mpb1off": "overheadbutton", "pb1on": "overheadbutton", "pb1off": "overheadbutton",
    "fcubutton": {"1": "fcuroundbuttonpress", "2": "fcuroundbuttonrelease", "": "fcupush"},
    "roundbutton": {"1": "lbutton", "2": "lbuton", "": "lbutton"},
    "autopilot_knob_push_button_on": "fcupush", "autopilot_knob_push_button_off": "fcupush",
    "QNHknob": "baroselector", "turnknob": "overheaddial", "smallknob": "knob_generic",
    "RMPknob": "knob_generic", "rmpknob": "knob_generic", "pulloutknob": "knob_generic", "rudtrim": "knob_generic",
    "mcdubuttons": {"1": "mcdupush", "2": "mcdurelease", "": "mcdupush"},
    "firetestbutton": "firebutton", "firepb": "overheadsquib", "firepbguard": "buttonguard", "flapcover": "buttonguard",
    "engmaster": "mixtureswitch", "clds": "chronobutton",
    "CHRon": "chronostart", "CHRoff": "chronostart", "RSTon": "chronoreset", "RSToff": "chronoreset",
    "SETon": "clockdate", "SEToff": "clockdate",
    "radio_push_button_on": "vhfbutton", "radio_push_button_off": "vhfbutton",
}

# ---------------------------------------------------------------------------
def live_sub(x, pattern, fn, flags=0):
    """Apply re.sub only outside <!-- comments -->."""
    parts = re.split(r"(<!--.*?-->)", x, flags=re.S)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(pattern, fn, parts[i], flags=flags)
    return "".join(parts)

def set_simvar(tag, name, units, idx):
    t = re.sub(r'\s(LocalVar|SimVar|Units|Index)="[^"]*"', "", tag)
    return re.sub(r"^(<\w+)", r'\1 SimVar="%s" Units="%s" Index="%s"' % (name, units, idx), t)

def set_localvar(tag, name, units="NUMBER"):
    t = re.sub(r'\s(LocalVar|SimVar|Units|Index)="[^"]*"', "", tag)
    return re.sub(r"^(<\w+)", r'\1 LocalVar="%s" Units="%s" Index="0"' % (name, units), t)

BLOCK = r"[ \t]*<Sound\b[^>]*?(?:/>|>.*?</Sound>)[ \t]*\n?"
def event(block):
    return re.search(r'WwiseEvent="([^"]+)"', block).group(1)

def drop_events(x, names):
    return live_sub(x, BLOCK, lambda m: "" if event(m.group(0)) in names else m.group(0), re.S)

def edit_events(x, names, fn):
    return live_sub(x, r"<Sound\b[^>]*?(?:/>|>.*?</Sound>)", lambda m: fn(m.group(0)) if event(m.group(0)) in names else m.group(0), re.S)

# ---------------------------------------------------------------------------
def build_sound(aek_xml):
    x = open(aek_xml, encoding="utf-8").read()

    # variables and model parts
    def tag(m):
        t = m.group(0)
        lv = re.search(r'LocalVar="([^"]+)"', t)
        if lv:
            k = lv.group(1).upper()
            if k in SIMVAR:
                t = set_simvar(t, *SIMVAR[k])
            elif k in LVAR:
                t = t.replace(lv.group(0), 'LocalVar="%s"' % LVAR[k])
        return re.sub(r'NodeName="([^"]+)"', lambda n: 'NodeName="%s"' % NODES.get(n.group(1), n.group(1)), t)
    x = live_sub(x, r"<(?:Sound|WwiseRTPC|Requires)\b[^>]*>", tag)

    # channel mix-ups in the AEK file
    x = edit_events(x, {"ENG2Exh_RR"}, lambda b: re.sub(r'(SimVar="TURB ENG N1"[^>]*?)Index="1"', r'\1Index="2"', b))
    x = edit_events(x, {"exteriorblastR_RR"}, lambda b: re.sub(r'(SimVar="TURB ENG N2"[^>]*?RTPCName=")SIMVAR_TURB_ENG_N1"', r'\1SIMVAR_TURB_ENG_N2"', b))
    x = edit_events(x, {"exteriorlightingoffL_RR"}, lambda b: re.sub(r'(<WwiseRTPC SimVar="TURB ENG N2"[^>]*?)Index="2"', r'\1Index="1"', b))
    x = edit_events(x, {"reversethrust1"}, lambda b: re.sub(r'(SimVar="AIRSPEED TRUE"[^>]*?)Index="2"', r'\1Index="0"', b))

    # APU sounds without a position: put them at the tail
    x = live_sub(x, r'<Sound (?![^>]*NodeName)([^>]*WwiseEvent="apu(?:start_ext|_avatar|start_avatar)?")', r'<Sound NodeName="%s" \1' % TAIL)

    # GE engine layers that have a Rolls-Royce twin: removed (the Voyager has Trents)
    live = re.sub(r"<!--.*?-->", "", x, flags=re.S)
    evs = set(re.findall(r'WwiseEvent="([^"]+)"', live))
    def twin(e):
        for c in (e.replace("_GE", "_RR"), e.replace("Left_GE", "L_RR").replace("Right_GE", "R_RR"), e.replace("L_inside_GE", "l_inside_RR")):
            if c != e and c in evs:
                return c
    x = drop_events(x, {e for e in evs if e.endswith("_GE") and twin(e)})

    # A330 radio volume variable that the Voyager never sets
    x = re.sub(r'[ \t]*<WwiseRTPC LocalVar="XMLVAR_SAT_2_VOLUME_CPT"[^>]*/>[ \t]*\n?', "", x)

    # AEK cockpit engine layers: cones turned round for the Voyager's fan nodes
    x = edit_events(x, {"ENG1Int_RR", "ENG2Int_RR"}, lambda b: b.replace('ConeHeading="180"', 'ConeHeading="0"'))
    x = edit_events(x, {"ENG1Exh_RR", "ENG2Exh_RR"}, lambda b: b.replace('ConeHeading="0"', 'ConeHeading="180"'))

    # per-engine N1/N2 -> scaled copies written by the exterior model patch
    def scaled(m):
        t = m.group(0)
        sv, idx = re.search(r'SimVar="TURB ENG (N[12])"', t), re.search(r'Index="([12])"', t)
        return set_localvar(t, "VOYAGER_SND_%s_%s" % (sv.group(1), idx.group(1))) if sv and idx else t
    x = live_sub(x, r"<(?:Sound|WwiseRTPC|Requires)\b[^>]*>", scaled)

    # replaced below with Voyager-specific versions
    x = drop_events(x, {"parkingbrakeset", "parkingbrakerelease", "flapshandle", "batteryclunk"})

    # cabin insulation: outside sounds (engines, wind) 6 dB louder against cockpit clicks
    x = x.replace('<Parameter Name="Insulation_ExitClosed" Value="-20"/>', '<Parameter Name="Insulation_ExitClosed" Value="-14"/>', 1)
    x = x.replace('<Parameter Name="Insulation_ExitOpen" Value="-20"/>', '<Parameter Name="Insulation_ExitOpen" Value="-8"/>', 1)

    # standard sim wind section
    assert "<WindSounds>" not in x
    x = x.replace("\t<SimVarSounds>", '\t<WindSounds>\n\t\t<Sound WwiseEvent="wind_sound" WwiseData="true" />\n\t</WindSounds>\n\n\t<SimVarSounds>', 1)

    # added sounds
    extra = []
    for ft, ev in [(2500, "A2500"), (1000, "A1000"), (500, "A500"), (400, "A400"), (300, "A300"), (200, "A200"),
                   (100, "A100"), (50, "A50"), (40, "A40"), (30, "A30"), (20, "A20"), (10, "A10"), (5, "A5")]:
        lo = ft - max(2, round(ft * 0.06))
        extra.append(
            f'<Sound WwiseData="true" WwiseEvent="{ev}" ViewPoint="Inside" NodeName="PEDALS_LEFT" SimVar="PLANE ALT ABOVE GROUND MINUS CG" Units="FEET" Index="0" Continuous="false">\n'
            f'\t\t\t<Range LowerBound="{lo}" UpperBound="{ft}" />\n'
            f'\t\t\t<Requires SimVar="VERTICAL SPEED" Units="FEET PER MINUTE" Index="0"><Range UpperBound="-150" /></Requires>\n'
            f'\t\t\t<Requires SimVar="SIM ON GROUND" Units="BOOL" Index="0"><Range UpperBound="0.5" /></Requires>\n'
            f'\t\t</Sound>')
    S = '<Sound WwiseData="true" WwiseEvent="{}" Continuous="false" ViewPoint="Inside" NodeName="{}" LocalVar="{}" Units="{}"><Range {} /></Sound>'
    extra.append(S.format("parkingbrakeset", "PEDALS_LEFT", "A32NX_PARK_BRAKE_LEVER_POS", "BOOL", 'LowerBound="0.5"'))
    extra.append(S.format("parkingbrakerelease", "PEDALS_LEFT", "A32NX_PARK_BRAKE_LEVER_POS", "BOOL", 'UpperBound="0.5"'))
    for v in ("0.00", "0.25", "0.50", "0.75", "1.00"):
        extra.append(S.format("flapshandle", "LEVER_FLAPS", "A32NX_FLAPS_HANDLE_PERCENT", "NUMBER", f'LowerBound="{v}" UpperBound="{v}"'))
    for var in ("A32NX_ELEC_DC_BAT_BUS_IS_POWERED", "A32NX_ELEC_DC_ESS_BUS_IS_POWERED"):
        extra.append(S.format("batteryclunk", "FUSES01", var, "BOOL", 'LowerBound="1"'))
        extra.append(S.format("batteryclunk", "FUSES01", var, "BOOL", 'UpperBound="0"'))
    extra.append('<Sound WwiseData="true" WwiseEvent="batteryc" ViewPoint="Inside" NodeName="PEDALS_LEFT" LocalVar="A32NX_ELEC_CONTACTOR_3XG_IS_CLOSED" Continuous="false">\n'
                 '\t\t\t<Range UpperBound="0.5" />\n\t\t</Sound>')
    assert x.count("</SimVarSounds>") == 1
    x = x.replace("</SimVarSounds>", "\n\t\t<!-- ===== added for the Voyager ===== -->\n\t\t" + "\n\t\t".join(extra) + "\n\t</SimVarSounds>")

    x = x.replace("<SoundInfo", "<!-- A330 Voyager sound patch: default A330 + AEK soundbanks driven by the Voyager's\n"
                  "     FlyByWire-style systems. Built from the AEK A330 sound.xml by build/build.py; see CHANGES.md. -->\n<SoundInfo", 1)
    return x

def remap_clicks(text, used):
    def sub(m):
        tagname, key = m.group(1), m.group(2).strip()
        if key not in CLICKS:
            return m.group(0)
        tgt = CLICKS[key]
        if isinstance(tgt, dict):
            slot = "1" if tagname.endswith(("_1", "_ON")) else "2" if tagname.endswith(("_2", "_OFF")) else ""
            tgt = tgt[slot]
        used.add(tgt)
        return f"<{tagname}>{tgt}</{tagname}>"
    return re.sub(r"<(WWISE_EVENT[A-Z_0-9]*)>([^<]*)</\1>", sub, text)

EXT_BLOCK = """		<!-- Sound patch: scaled copies of N1 and N2 for the A330 sound set (Voyager TOGA N1 83.6 -> 90.0, N2 103.3 -> 95.0) -->
		<Component ID="A330_SOUND_N1_SCALE">
			<UseTemplate Name="ASOBO_GT_Update">
				<FREQUENCY>30</FREQUENCY>
				<UPDATE_CODE>
					(L:A32NX_ENGINE_N1:1, Number) {n1} * (&gt;L:VOYAGER_SND_N1_1, Number)
					(L:A32NX_ENGINE_N1:2, Number) {n1} * (&gt;L:VOYAGER_SND_N1_2, Number)
					(L:A32NX_ENGINE_N2:1, Number) {n2} * (&gt;L:VOYAGER_SND_N2_1, Number)
					(L:A32NX_ENGINE_N2:2, Number) {n2} * (&gt;L:VOYAGER_SND_N2_2, Number)
				</UPDATE_CODE>
			</UseTemplate>
		</Component>

	</Behaviors>""".format(n1=N1_SCALE, n2=N2_SCALE)

VARIANTS = {"model": "MRTT_Ext.xml", "model.Boom": "MRTT_Ext_Boom.xml", "model.GEBoom": "MRTT_Ext_Boom_GE.xml", "model.KC3": "KC3_MRTT_Ext.xml"}

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--aek", required=True); ap.add_argument("--voyager", required=True)
    ap.add_argument("--headwind", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    voy_out = os.path.join(a.out, "SimObjects", "Airplanes", "A330_VOYAGER")

    # exterior models: scaled N1/N2
    for folder, name in VARIANTS.items():
        t = open(os.path.join(a.voyager, folder, name), encoding="utf-8").read()
        assert t.count("</Behaviors>") == 1 and "VOYAGER_SND" not in t
        t = re.sub(r"[ \t]*</Behaviors>", EXT_BLOCK, t, count=1)
        os.makedirs(os.path.join(voy_out, folder), exist_ok=True)
        open(os.path.join(voy_out, folder, name), "w", encoding="utf-8", newline="").write(t)

    # Headwind templates -> VOYAGER_SND copy with A330/AEK click names
    used = set()
    tpl_out = os.path.join(a.out, "ModelBehaviorDefs", "VOYAGER_SND")
    for src in glob.glob(os.path.join(a.headwind, "**", "*.xml"), recursive=True):
        rel = os.path.relpath(src, a.headwind)
        if rel.startswith("Exterior") or os.path.basename(rel) == "A32NX_Exterior.xml":
            continue
        dst = os.path.join(tpl_out, rel); os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, "w", encoding="utf-8", newline="").write(remap_clicks(open(src, encoding="utf-8").read(), used))

    # interior models: use the VOYAGER_SND templates
    for folder in VARIANTS:
        t = open(os.path.join(a.voyager, folder, "A330_NEO_INTERIOR_MRTT.xml"), encoding="utf-8").read()
        for old, new in (("A339X\\Interior\\A32NX_Interior_Includes.xml", "VOYAGER_SND\\Interior\\A32NX_Interior_Includes.xml"),
                         ("A339X\\generated\\A32NX_Interior_Generics.xml", "VOYAGER_SND\\generated\\A32NX_Interior_Generics.xml")):
            assert t.count(old) == 1, old
            t = t.replace(old, new)
        open(os.path.join(voy_out, folder, "A330_NEO_INTERIOR_MRTT.xml"), "w", encoding="utf-8", newline="").write(remap_clicks(t, used))

    # sound.xml, with the click sounds declared
    x = build_sound(a.aek)
    have = set(re.findall(r'WwiseEvent="([^"]+)"', re.search(r"<AnimationSounds>(.*?)</AnimationSounds>", x, re.S).group(1)))
    add = "\n\t\t".join(f'<Sound WwiseData="true" WwiseEvent="{e}" ViewPoint="Inside"/>' for e in sorted(used - have))
    x = x.replace("</AnimationSounds>", "\t<!-- Voyager cockpit controls (via VOYAGER_SND templates) -->\n\t\t" + add + "\n\t</AnimationSounds>", 1)
    for p in (os.path.join(voy_out, "sound", "sound.xml"), os.path.join(a.out, "_setup", "sound.xml")):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(x)
    print("built into", a.out)

if __name__ == "__main__":
    main()
