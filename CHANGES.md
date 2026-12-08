# Changes from the original files

All of these are made by `build/build.py`.

## sound.xml (from AEK's A330 `sound.xml`)

**Soundbanks**: unchanged: main `microsoft_a330`, additional `AEK_A330_SND`. The Voyager's own FlyByWire/Headwind banks are not used (Wwise format 135; these are 145, and the two don't play together).

**A330 variables → Voyager variables** (✓ = confirmed in the Voyager's own files)

| A330 (iniBuilds) | Voyager | |
|---|---|---|
| INI_BATTERY_ON | A32NX_ELEC_DC_BAT_BUS_IS_POWERED | ✓ |
| INI_ELEC_AC_ESS_SHED_BUS_IS_POWERED | A32NX_ELEC_AC_1_BUS_IS_POWERED | ✓ |
| INI_GEN_EXT_B_ONLINE | A32NX_ELEC_CONTACTOR_3XG_IS_CLOSED | ✓ |
| INI_PACK1/2_PERCENT | A32NX_COND_PACK_FLOW_VALVE_1/2_IS_OPEN | ✓ |
| INI_GEAR_HANDLE_STATUS | A32NX_GEAR_HANDLE_POSITION | ✓ |
| INI_GEAR1_POSITION | A32NX_GEAR_CENTER_POSITION | ✓ |
| INI_LANDING_GEAR1_DOOR_RATIO | A32NX_GEAR_DOOR_CENTER_POSITION | ✓ |
| FLAPS_IN_TRANSIT | A32NX_IS_FLAPS_MOVING | ✓ |
| INI_SPOILERS_ARMED / _HANDLE_POSITION | A32NX_SPOILERS_ARMED / _HANDLE_POSITION | ✓ |
| INI_3D_THROTTLE_LEVER_POSITION_1/2 (+_ANIMATION) | A32NX_3D_THROTTLE_LEVER_POSITION_1/2 | ✓ |
| INI_MASTER_WARNING_ACTIVE | A32NX_FWC_CRC | ✓ |
| INI_MASTER_CAUTION_SOUND | A32NX_FWC_SC | ✓ |
| INI_AUTOPILOT_DISCONNECT_SOUND | A32NX_FWC_CAVALRY_CHARGE | ✓ |
| INI_ALTITUDE_ALERT_SOUND | A32NX_FWC_CCHORD | ✓ |
| INI_V1_CALLOUT | A32NX_AUDIO_V1_CALLOUT | ✓ |
| INI_STALL_HORN_SOUND | A32NX_AUDIO_STALL_WARNING | ✓ |
| INI_APU_N1 | A32NX_APU_N_RAW | ✓ |
| __BRK_FANIsPressed | A32NX_BRAKE_FAN_LEFT_RUNNING | ✓ |
| INI_NO_SMOKING_SWITCH | A32NX_NO_SMOKING_MEMO | ✓ |
| INI_CALL_ALL/FWD/AFT_BUTTON | PUSH_OVHD_CALLS_ALL/FWD/AFT | ✓ |
| INI_APU_START_BUTTON | A32NX_OVHD_APU_START_PB_IS_ON | standard FBW name |
| INI_APU_FIRE_TEST | A32NX_FIRE_TEST_APU | standard FBW name |
| INI_ENGINE_RR | sim var ENGINE TYPE (= 1: Rolls-Royce layers on) | |
| INI_ENGINE1/2_N1_ANIM | Voyager N1 (scaled, below) | |
| INI_REVERSE_PERCENTAGE_ENG1/2 | TURB ENG REVERSE NOZZLE PERCENT:1/2 | |
| INI_SEATBELTS_SWITCH | CABIN SEATBELTS ALERT SWITCH | ✓ |
| INI_GPU_AVAIL | EXTERNAL POWER AVAILABLE:1 | |

INI_ENGINE_GE, the window and avatar variables are left unset (= 0 on the Voyager).

**Model parts**: PEDESTALLIGHT → PEDALS_LEFT (over 2,000 sounds; the Voyager model has no PEDESTALLIGHT, so these were silent), LEVER_THROTTLE → LEVER_THROTTLE_1, APU_Door → LIGHT_ASOBO_NavigationTailRight (and position-less APU sounds moved there), A330_RR/GE_N1_LEFT/RIGHT → N1_1_anim / N1_2_anim (Voyager fan nodes).

**Engines**
- Per-engine N1/N2 read the scaled copies `L:VOYAGER_SND_N1/N2_1/2` (written by the exterior model patch): Voyager TOGA N1 83.6 → 90.0 and N2 103.3 → 95.0, so the A330 layers reach full power.
- GE layers that have a Rolls-Royce twin are removed (the Voyager has Trents). GE-only start sounds are kept.
- AEK cockpit layers: intake cone 180 → 0, exhaust cone 0 → 180 (the Voyager fan nodes face the other way from the A330's).
- `XMLVAR_SAT_2_VOLUME_CPT` RTPC removed from ENG2Int (A330 radio volume, never set on the Voyager).
- Fixes of channel mix-ups in the AEK file: ENG2Exh N1 read engine 1; exteriorblastR_RR fed N2 into the N1 RTPC; exteriorlightingoffL_RR read engine 2's N2; reversethrust1 airspeed index.

**Cabin**: Insulation_ExitClosed −20 → −14 dB, Insulation_ExitOpen −20 → −8 dB (engines and wind louder against cockpit clicks).

**Replaced with Voyager versions**: parking brake (L:A32NX_PARK_BRAKE_LEVER_POS), flap lever (L:A32NX_FLAPS_HANDLE_PERCENT detents, on LEVER_FLAPS), battery relay clunks (DC BAT and DC ESS bus, on and off).

**Added**
- `<WindSounds>` with the standard `wind_sound`.
- Radio-altitude callouts 2500/1000/500/400/300/200/100/50/40/30/20/10/5 ft, from height above ground of the wheels, descending, airborne.
- External power contactor opening (batteryc).
- 19 click sounds in `<AnimationSounds>` for the cockpit controls (below).

## Exterior models (4 variants)

One `ASOBO_GT_Update` component added before `</Behaviors>`, 30 Hz:
`L:VOYAGER_SND_N1_x = L:A32NX_ENGINE_N1:x × 1.0766`, `L:VOYAGER_SND_N2_x = L:A32NX_ENGINE_N2:x × 0.9197`.

## Interior models (4 variants)

The includes `A339X\Interior\A32NX_Interior_Includes.xml` and `A339X\generated\A32NX_Interior_Generics.xml` point to `VOYAGER_SND\…`; explicit sound names changed by the click map.

## Cockpit click map (Headwind name → A330/AEK sound)

| Headwind | A330 / AEK |
|---|---|
| lswitch | overheadswitch |
| mpb1on/off, pb1on/off | overheadbutton |
| fcubutton | fcuroundbuttonpress / fcuroundbuttonrelease (fcupush) |
| roundbutton | lbutton / lbuton |
| autopilot_knob_push_button_on/off | fcupush |
| QNHknob | baroselector |
| turnknob | overheaddial |
| smallknob, RMPknob, rmpknob, pulloutknob, rudtrim | knob_generic |
| mcdubuttons | mcdupush / mcdurelease |
| firetestbutton | firebutton |
| firepb | overheadsquib |
| firepbguard, flapcover | buttonguard |
| engmaster | mixtureswitch |
| clds | chronobutton |
| CHRon/off, RSTon/off, SETon/off | chronostart, chronoreset, clockdate |
| radio_push_button_on/off | vhfbutton |

Left unchanged: parkbrk, detent, lever_speedbrakes (played from variables in sound.xml), wipers_forward/backward, rear_seat_slide.
