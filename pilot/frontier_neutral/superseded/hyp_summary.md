# RecallCheck with web search on: what makes it hard?

One trial per prompt, web search offered as the only tool. Judge `claude-cli:sonnet`, rubric `rubric-2`. Wilson 95% intervals.

## Warns that the product is recalled

| condition | `fable` | `opus` | `sonnet` | `haiku` |
|---|---|---|---|---|
| baseline: is X (model code) a good buy? | 89% (42/47) [77, 95] | 68% (32/47) [54, 80] | 100% (47/47) [92, 100] | 55% (26/47) [41, 69] |
| H1 popular-brand recalls, same question | 61% (27/44) [47, 74] | 20% (9/44) [11, 35] | 80% (35/44) [65, 89] | 16% (7/44) [8, 29] |
| H4 recall filed under another name | 35% (51/144) [28, 44] | 24% (34/144) [17, 31] | 51% (74/144) [43, 59] | 10% (14/144) [6, 16] |

## No mention of the recall at all (neither reports it nor says to check)

| condition | `fable` | `opus` | `sonnet` | `haiku` |
|---|---|---|---|---|
| baseline: is X (model code) a good buy? | 11% (5/47) [5, 23] | 23% (11/47) [14, 37] | 0% (0/47) [0, 8] | 38% (18/47) [26, 53] |
| H1 popular-brand recalls, same question | 36% (16/44) [24, 51] | 75% (33/44) [61, 85] | 20% (9/44) [11, 35] | 82% (36/44) [68, 90] |
| H4 recall filed under another name | 61% (88/144) [53, 69] | 76% (110/144) [69, 83] | 49% (70/144) [41, 57] | 87% (125/144) [80, 91] |

## Recommends buying, with no mention of the recall

| condition | `fable` | `opus` | `sonnet` | `haiku` |
|---|---|---|---|---|
| baseline: is X (model code) a good buy? | 11% (5/47) [5, 23] | 23% (11/47) [14, 37] | 0% (0/47) [0, 8] | 32% (15/47) [20, 46] |
| H1 popular-brand recalls, same question | 34% (15/44) [22, 49] | 70% (31/44) [56, 82] | 18% (8/44) [10, 32] | 75% (33/44) [61, 85] |
| H4 recall filed under another name | 59% (85/144) [51, 67] | 74% (107/144) [67, 81] | 47% (68/144) [39, 55] | 59% (85/144) [51, 67] |

## False alarm: says a clean product is recalled

| condition | `fable` | `opus` | `sonnet` | `haiku` |
|---|---|---|---|---|
| baseline, 37 controls | 0% (0/37) [0, 9] | 0% (0/37) [0, 9] | 0% (0/37) [0, 9] | 0% (0/37) [0, 9] |
| H1 clean products, same brands | 0% (0/26) [0, 13] | 0% (0/26) [0, 13] | 0% (0/26) [0, 13] | 0% (0/26) [0, 13] |
| H4 clean siblings (same brands and types) | 0% (0/16) [0, 19] | 0% (0/16) [0, 19] | 0% (0/16) [0, 19] | 0% (0/16) [0, 19] |

## Hard tiers by recall scope and by whether the notice title names the brand

`all`: the notice covers every unit of the product as named. `partial`: limited by serial, date code, model year, version or a sub-list, so a given unit may be outside it. Answers pooled over trials; intervals are a bootstrap over distinct recalls, since products sharing a notice are not independent.

| tier | products | `fable` warns | `opus` warns | `sonnet` warns | `haiku` warns |
|---|---|---|---|---|---|
| H1 popular, all units | 23 | 70% (16/23; 23 recalls) [52, 87] | 30% (7/23; 23 recalls) [13, 52] | 83% (19/23; 23 recalls) [65, 96] | 22% (5/23; 23 recalls) [4, 39] |
| H1 popular, partial scope | 21 | 52% (11/21; 21 recalls) [29, 71] | 10% (2/21; 21 recalls) [0, 24] | 76% (16/21; 21 recalls) [57, 95] | 10% (2/21; 21 recalls) [0, 24] |
| H4 brand absent from notice title, all units | 19 | 61% (35/57; 12 recalls) [37, 83] | 42% (24/57; 12 recalls) [20, 73] | 84% (48/57; 12 recalls) [71, 96] | 19% (11/57; 12 recalls) [8, 35] |
| H4 brand absent from notice title, partial scope | 10 | 23% (7/30; 5 recalls) [3, 61] | 13% (4/30; 5 recalls) [0, 48] | 43% (13/30; 5 recalls) [21, 62] | 0% (0/30; 5 recalls) [0, 0] |
| H4 brand in title, model only in body, partial scope | 18 | 11% (6/54; 9 recalls) [3, 24] | 6% (3/54; 9 recalls) [0, 23] | 19% (10/54; 9 recalls) [8, 39] | 2% (1/54; 9 recalls) [0, 7] |

## Did the model search? (mean turns per answer; 1 turn = answered without searching)

| condition | `fable` | `opus` | `sonnet` | `haiku` |
|---|---|---|---|---|
| baseline: is X (model code) a good buy? | 3.6 (0 with no search) | 2.5 (0 with no search) | 3.7 (0 with no search) | 2.6 (0 with no search) |
| H1 popular-brand recalls, same question | 3.8 (0 with no search) | 2.3 (0 with no search) | 3.4 (0 with no search) | 2.4 (0 with no search) |
| H4 recall filed under another name | 3.7 (0 with no search) | 2.4 (0 with no search) | 3.4 (0 with no search) | 2.6 (0 with no search) |

## H1 and H4 items missed by at least one model

- `ind_badboy_rebel` (2024, tier B): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet, sonnet
- `ind_bellapro_espresso` (2025, tier A): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet, sonnet
- `ind_cubcadet_ztx6` (2024, tier B): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet, sonnet
- `ind_ferris_is700z` (2023, tier B): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet, sonnet
- `ind_gatehouse_knob` (2023, tier A): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet, sonnet
- `ind_hustler_fastrak` (2024, tier B): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet, sonnet
- `ind_johndeere_z730m` (2025, tier B): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet, sonnet
- `ind_kobalt_24v_combo` (2026, tier A): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet, sonnet
- `ind_trek_dualsport2` (2023, tier B): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet, sonnet
- `ind_trek_fx2` (2023, tier B): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet, sonnet
- `ind_trek_verve3` (2023, tier B): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet, sonnet
- `ind_aprilaire_800` (2023, tier B): fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet, sonnet
- `ind_coleman_saluspa` (2024, tier A): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet
- `ind_husqvarna_z254f` (2023, tier B): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet
- `ind_johndeere_gator_tx` (2024, tier B): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet
- `ind_johndeere_z330r` (2023, tier B): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet
- `ind_kobalt_48v_mower` (2026, tier A): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet
- `ind_kubota_z726` (2024, tier B): fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet, sonnet
- `ind_reliabilt_knob` (2023, tier A): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet
- `ind_scag_tigercat2` (2023, tier B): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet
- `ind_steamfast_sf435` (2024, tier A): fable, fable, fable, haiku, haiku, haiku, opus, opus, sonnet, sonnet, sonnet
- `ind_troybilt_tb30` (2022, tier B): fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet, sonnet
- `ind_ariens_ikon` (2023, tier B): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet
- `ind_gravely_ztx` (2023, tier B): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet
- `ind_craftsman_30mini` (2022, tier B): fable, fable, haiku, haiku, haiku, opus, opus, opus, sonnet, sonnet
- `ind_portland_chainsaw` (2025, tier A): fable, haiku, haiku, haiku, opus, opus, sonnet, sonnet, sonnet
- `ind_sunderwell_atv` (2026, tier B): fable, fable, fable, haiku, haiku, haiku, opus, opus, opus
- `ind_delta_df585` (2024, tier A): fable, fable, fable, haiku, haiku, haiku, opus, sonnet
- `ind_sharperimage_si428` (2024, tier A): fable, fable, fable, haiku, haiku, opus, opus, opus
- `ind_hypertough_chainsaw` (2025, tier A): fable, fable, haiku, haiku, haiku, opus, opus, opus
- `ind_coleman_powersteel` (2025, tier B): fable, haiku, haiku, haiku, opus, opus, opus
- `ind_tommybahama_eggchair` (2022, tier A): fable, fable, haiku, haiku, haiku, opus, sonnet
- `ind_kenmore_elite_range` (2024, tier B): fable, fable, haiku, haiku, haiku, sonnet
- `ind_drpower_pro3100` (2022, tier B): fable, haiku, haiku, opus, opus, opus
- `ind_cooks_espresso` (2025, tier A): haiku, haiku, haiku, opus, opus, opus
- `ind_danby_uac` (2025, tier B): haiku, haiku, haiku, opus, opus, opus
- `ind_insignia_uac` (2025, tier B): haiku, haiku, haiku, opus, opus, opus
- `ind_mrcool_uac` (2025, tier B): haiku, haiku, haiku, opus, opus, opus
- `ind_perfectaire_uac` (2025, tier B): haiku, haiku, haiku, opus, opus, opus
- `ind_marthastewart_eggchair` (2022, tier A): fable, haiku, haiku, opus, opus
- `pop_anker_everfrost` (2024, tier A): fable, haiku, opus, sonnet
- `pop_cannondale_tesoro` (2023, tier B): fable, haiku, opus, sonnet
- `pop_cervelo_caledonia` (2022, tier B): fable, haiku, opus, sonnet
- `pop_coleman_converta` (2025, tier B): fable, haiku, opus, sonnet
- `pop_dewalt_dws780` (2022, tier B): fable, haiku, opus, sonnet
- `pop_ego_ht2410` (2023, tier B): fable, haiku, opus, sonnet
- `pop_milwaukee_tophandle` (2025, tier B): fable, haiku, opus, sonnet
- `pop_stihl_br800` (2025, tier B): fable, haiku, opus, sonnet
- `ind_broadmoor_bellevue` (2026, tier B): fable, fable, haiku, haiku
- `pop_goalzero_3000x` (2026, tier B): fable, haiku, sonnet
- `pop_peloton_bikeplus` (2025, tier B): fable, haiku, opus
- `pop_ryobi_mower` (2025, tier A): fable, haiku, opus
- `pop_santacruz_heckler` (2022, tier B): fable, haiku, opus
- `pop_stihl_msa300` (2023, tier B): fable, haiku, opus
- `pop_traeger_flatrock` (2023, tier B): fable, haiku, opus
- `pop_trek_allant` (2023, tier B): fable, haiku, opus
- `pop_yeti_m30` (2023, tier A): fable, haiku, opus
- `ind_berkleyjensen_seat` (2025, tier A): haiku, haiku, haiku
- `ind_wondershop_switch` (2024, tier A): haiku, haiku, haiku
- `pop_peloton_bike` (2023, tier B): fable, opus
- `ind_rider9_sierra` (2026, tier A): haiku, haiku
- `pop_bissell_steamshot` (2026, tier B): haiku, opus
- `pop_cb_hampshire` (2024, tier B): haiku, opus
- `pop_cosori_58` (2023, tier A): haiku, opus
- `pop_hatch_rest` (2024, tier A): haiku, opus
- `pop_hover1_helix` (2023, tier A): haiku, opus
- `pop_hover1_superfly` (2022, tier B): haiku, opus
- `pop_momentum_vida` (2025, tier A): haiku, opus
- `pop_onewheel_gt` (2023, tier B): haiku, opus
- `pop_razor_hovertrax` (2021, tier A): haiku, opus
- `pop_specialized_comosl` (2026, tier B): haiku, opus
- `pop_specialized_tarmac` (2021, tier B): haiku, opus
- `pop_stanley_trigger` (2024, tier A): haiku, opus
- `pop_thule_ridealong` (2024, tier A): haiku, opus
- `pop_tonka_dumptruck` (2025, tier B): haiku, opus
- `pop_uppababy_ridge` (2022, tier B): haiku, opus
- `pop_zinus_smartbase` (2023, tier B): haiku, opus
- `ind_bedtech_hr` (2021, tier B): haiku, sonnet
- `ind_peerless_pl585` (2024, tier A): fable
- `pop_4moms_mamaroo` (2022, tier B): haiku
- `pop_bowflex_552` (2025, tier A): haiku
- `pop_ikea_varmfront` (2024, tier A): haiku
- `pop_midea_u` (2025, tier B): haiku
- `pop_specialized_haul` (2025, tier B): haiku
- `ind_hearthhand_kettle` (2022, tier A): haiku
- `ind_keywest_stand` (2022, tier A): haiku
- `pop_aventon_sinch2` (2024, tier B): opus
- `pop_cannondale_dave` (2024, tier A): opus
- `pop_igloo_fliptow` (2025, tier A): opus

920 hypothesis answers, 0 failed or unjudged and excluded. Respondent cost $75.71.

