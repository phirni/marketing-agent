# Evaluation report

Output: `output.csv` · Requests: `marketing_requests.csv` · Cases evaluated: 500

Verdicts: PASS 270 · WARN 230 · FAIL 0

## File checks

- header, case coverage, single-line JSON, LF endings: OK

## Most common issues


## Most common warnings

- 189 × request is about the creative but creative_recommendations_json is empty
- 48 × request mentions a test but no proposed comparison
- 15 × ad_N@scope_N video creative check without timestamp evidence
- 8 × ad_N@scope_N passes checks and has room while $150 is unallocated (check creative/placemen
- 8 × ad_N@scope_N passes checks and has room while $15 is unallocated (check creative/placement
- 4 × ad_N@scope_N passes checks and has room while $125 is unallocated (check creative/placemen
- 4 × request prices a test but no estimated_cost_usd
- 2 × ad_N@scope_N passes checks and has room while $130 is unallocated (check creative/placemen
- 2 × ad_N@scope_N passes checks and has room while $140 is unallocated (check creative/placemen
- 2 × ad_N@scope_N passes checks and has room while $120 is unallocated (check creative/placemen
- 1 × ad_N@scope_N passes checks and has room while $22 is unallocated (check creative/placement
- 1 × ad_N@scope_N passes checks and has room while $32 is unallocated (check creative/placement
- 1 × ad_N@scope_N passes checks and has room while $135 is unallocated (check creative/placemen
- 1 × ad_N@scope_N passes checks and has room while $19 is unallocated (check creative/placement
- 1 × ad_N@scope_N passes checks and has room while $27 is unallocated (check creative/placement

## Verdict per case

| case_id | verdict | evidence | reasoning | decision | steps checked |
|---|---|---|---|---|---|
| case_36 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_09@scope_1379 $125: spend 1340.64, outcomes 280, secondary 42/1162 |
| case_37 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 100 + unallocated 30; ad_98@scope_655 $65: spend 1045, outcomes 154, secondary 88/1112; ad_98@scope_656 $35: spend 1110.34, outcomes 55, secondary 22/352 |
| case_38 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 145 + unallocated 0; ad_67@scope_329 $145: spend 1007.36, outcomes 384, secondary 82/1025 |
| case_41 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 135: allocated 135 + unallocated 0; ad_147@scope_140 $135: spend 665.35, outcomes 175, secondary 49/714 |
| case_43 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_41@scope_333 $160: spend 82.98, outcomes 20, secondary 4/56 |
| case_44 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_50@scope_1380 $125: spend 775.1, outcomes 200, secondary 18/420 |
| case_46 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_58@scope_1082 $135: spend 310.15, outcomes 75, secondary 25/240 |
| case_47 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 135: allocated 135 + unallocated 0; ad_162@scope_177 $135: spend 453.12, outcomes 104, secondary 40/372 |
| case_48 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 130 + unallocated 0; ad_160@scope_173 $130: spend 342.36, outcomes 100, secondary 24/125 |
| case_49 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_72@scope_666 $150: spend 382.88, outcomes 64, secondary 24/316 |
| case_50 | WARN | ok | (warn) request mentions a test but no proposed comparison | ok | budget 166: allocated 115 + unallocated 51; ad_01@scope_287 $47: spend 91, outcomes 21, secondary 4/48; ad_05@scope_288 $68: spend 91, outcomes 15, secondary 4/45 |
| case_52 | WARN | ok | ok | (warn) ad_167@scope_191 passes checks and has room while $150 is unallocated (check creative/placement rules); (warn) ad_71@scope_191 passes checks and has room while $150 is unallocated (check creative/placement rules) | budget 150: allocated 0 + unallocated 150 |
| case_54 | PASS | ok | ok | ok | budget 160: allocated 150 + unallocated 10; ad_41@scope_336 $150: spend 1453.08, outcomes 108, secondary 90/1180 |
| case_55 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 60 + unallocated 60; ad_47@scope_338 $60: spend 316.95, outcomes 60, secondary 30/565 |
| case_57 | PASS | ok | ok | ok | budget 145: allocated 145 + unallocated 0; ad_28@scope_1085 $145: spend 428.28, outcomes 84, secondary 12/180 |
| case_58 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_131@scope_241 $120: spend 615.9, outcomes 55, secondary 28/315 |
| case_59 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_101@scope_340 $135: spend 1024.2, outcomes 160, secondary 60/970 |
| case_60 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 150: allocated 150 + unallocated 0; ad_71@scope_343 $150: spend 373.48, outcomes 40, secondary 32/400 |
| case_61 | PASS | ok | ok | ok | budget 140: allocated 140 + unallocated 0; ad_64@scope_1087 $140: spend 635.16, outcomes 78, secondary 6/264; creative rule case_61 verified (1 checks) |
| case_62 | PASS | ok | ok | ok | budget 125: allocated 62 + unallocated 63; ad_136@scope_675 $62: spend 447.55, outcomes 80, secondary 60/580 |
| case_63 | PASS | ok | ok | ok | budget 145: allocated 131 + unallocated 14; ad_28@scope_345 $131: spend 414.16, outcomes 48, secondary 36/468 |
| case_64 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_132@scope_1089 $120: spend 294.12, outcomes 36, secondary 16/252; creative rule case_64 verified (1 checks) |
| case_65 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_58@scope_347 $135: spend 300.72, outcomes 69, secondary 27/288 |
| case_67 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_124@scope_349 $155: spend 958.08, outcomes 112, secondary 12/190 |
| case_68 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_92@scope_1092 $125: spend 885.82, outcomes 195, secondary 26/416 |
| case_70 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_92@scope_351 $125: spend 79.45, outcomes 19, secondary 3/38 |
| case_71 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_200@scope_1094 $150: spend 685.71, outcomes 51, secondary 20/300; creative rule ad-limit_819 verified (3 checks) |
| case_72 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_85@scope_1097 $120: spend 768.74, outcomes 147, secondary 14/224 |
| case_73 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_135@scope_1100 $125: spend 373.04, outcomes 76, secondary 16/160 |
| case_74 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_127@scope_352 $160: spend 77.56, outcomes 22, secondary 4/55 |
| case_75 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_54@scope_1102 $130: spend 503.2, outcomes 40, secondary 22/124; creative rule ad-limit_638 verified (2 checks) |
| case_76 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_23@scope_353 $135: spend 1234.08, outcomes 192, secondary 97/110 |
| case_77 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 120 + unallocated 0; ad_158@scope_167 $120: spend 720.12, outcomes 162, secondary 48/672 |
| case_78 | WARN | ok | ok | (warn) ad_218@scope_1104 passes checks and has room while $125 is unallocated (check creative/placement rules); (warn) ad_219@scope_1104 passes checks and has room while $125 is unallocated (check creative/placement rules) | budget 125: allocated 0 + unallocated 125 |
| case_80 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 140 + unallocated 0; ad_178@scope_221 $140: spend 369.9, outcomes 84, secondary 3/315 |
| case_81 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_123@scope_355 $155: spend 96.14, outcomes 21, secondary 4/72 |
| case_82 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | (warn) ad_136@scope_1382 passes checks and has room while $15 is unallocated (check creative/placement rules) | budget 125: allocated 110 + unallocated 15; ad_135@scope_1381 $72: spend 407.45, outcomes 80, secondary 60/660; ad_136@scope_1382 $38: spend 407.45, outcomes 50, secondary 36/344 |
| case_83 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 77 + unallocated 78; ad_76@scope_356 $77: spend 764.64, outcomes 66, secondary 72/452 |
| case_85 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 130 + unallocated 0; ad_97@scope_213 $130: spend 476.84, outcomes 84, secondary 63/665 |
| case_86 | WARN | (warn) ad_208@scope_1106 video creative check without timestamp evidence | ok | ok | budget 160: allocated 160 + unallocated 0; ad_208@scope_1106 $160: spend 791.44, outcomes 101, secondary 24/368; creative rule ad-limit_867 verified (2 checks) |
| case_87 | PASS | ok | ok | ok | budget 130: allocated 65 + unallocated 65; ad_12@scope_360 $65: spend 77.87, outcomes 13, secondary 8/102 |
| case_88 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 166: allocated 149 + unallocated 17; ad_01@scope_289 $81: spend 91, outcomes 21, secondary 4/48; ad_05@scope_290 $68: spend 91, outcomes 15, secondary 4/45 |
| case_89 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 150: allocated 150 + unallocated 0; ad_33@scope_154 $150: spend 686.16, outcomes 84, secondary 54/618 |
| case_90 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_09@scope_683 $125: spend 188.62, outcomes 38, secondary 8/244 |
| case_91 | PASS | ok | ok | ok | budget 174: allocated 147 + unallocated 27; ad_58@scope_313 $83: spend 109, outcomes 26, secondary 5/53; ad_61@scope_314 $64: spend 109, outcomes 20, secondary 5/50 |
| case_93 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_214@scope_1108 $155: spend 703.52, outcomes 74, secondary 24/504; creative rule ad-limit_903 verified (2 checks) |
| case_94 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_71@scope_692 $150: spend 492.75, outcomes 70, secondary 60/765 |
| case_99 | PASS | ok | ok | ok | budget 145: allocated 145 + unallocated 0; ad_67@scope_1111 $145: spend 1406.72, outcomes 252, secondary 28/630 |
| case_100 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 160: allocated 160 + unallocated 0; ad_127@scope_1383 $95: spend 661.71, outcomes 140, secondary 65/815; ad_128@scope_1384 $65: spend 661.71, outcomes 91, secondary 64/840 |
| case_101 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_102@scope_1113 $135: spend 709.17, outcomes 161, secondary 21/357; creative rule ad-limit_650 verified (4 checks) |
| case_102 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_13@scope_361 $130: spend 73.99, outcomes 22, secondary 9/122 |
| case_103 | WARN | ok | (warn) request mentions a test but no proposed comparison | (warn) ad_54@scope_1115 passes checks and has room while $22 is unallocated (check creative/placement rules) | budget 130: allocated 108 + unallocated 22; ad_55@scope_1115 $108: spend 315.6, outcomes 24, secondary 18/106; creative rule ad-limit_644 verified (2 checks) |
| case_106 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_117@scope_1118 $150: spend 1003.99, outcomes 195, secondary 29/348 |
| case_107 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_156@scope_160 $160: spend 582.48, outcomes 168, secondary 80/936 |
| case_109 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 135: allocated 67 + unallocated 68; ad_61@scope_366 $67: spend 322.44, outcomes 44, secondary 36/356 |
| case_111 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 130 + unallocated 0; ad_140@scope_370 $130: spend 440.05, outcomes 80, secondary 42/420 |
| case_112 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 120 + unallocated 0; ad_172@scope_204 $120: spend 863.12, outcomes 224, secondary 80/904 |
| case_113 | PASS | ok | ok | ok | budget 174: allocated 109 + unallocated 65; ad_58@scope_311 $45: spend 109, outcomes 26, secondary 5/53; ad_61@scope_312 $64: spend 109, outcomes 20, secondary 5/50 |
| case_114 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_81@scope_372 $160: spend 114.08, outcomes 21, secondary 6/76 |
| case_115 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_09@scope_704 $125: spend 801.44, outcomes 128, secondary 8/408 |
| case_116 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 150: allocated 150 + unallocated 0; ad_72@scope_373 $150: spend 586.98, outcomes 90, secondary 60/600 |
| case_117 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_21@scope_706 $135: spend 627.75, outcomes 153, secondary 24/488 |
| case_118 | PASS | ok | ok | ok | budget 155: allocated 77 + unallocated 78; ad_38@scope_376 $77: spend 103.95, outcomes 10, secondary 5/91 |
| case_119 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 65 + unallocated 65; ad_55@scope_377 $65: spend 318.78, outcomes 30, secondary 39/216 |
| case_121 | PASS | ok | ok | ok | budget 184: allocated 122 + unallocated 62; ad_92@scope_319 $52: spend 92, outcomes 26, secondary 4/53; ad_93@scope_320 $70: spend 92, outcomes 19, secondary 4/49 |
| case_122 | PASS | ok | ok | ok | budget 176: allocated 139 + unallocated 37; ad_102@scope_325 $68: spend 106, outcomes 21, secondary 2/48; ad_101@scope_326 $71: spend 106, outcomes 15, secondary 3/45 |
| case_123 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 135: allocated 135 + unallocated 0; ad_176@scope_217 $135: spend 606.06, outcomes 162, secondary 36/480 |
| case_124 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 72 + unallocated 73; ad_114@scope_381 $72: spend 454.85, outcomes 50, secondary 40/535 |
| case_126 | PASS | ok | ok | ok | budget 145: allocated 145 + unallocated 0; ad_199@scope_1120 $145: spend 801.9, outcomes 53, secondary 36/558; creative rule ad-limit_807 verified (2 checks) |
| case_127 | WARN | (warn) ad_196@scope_1122 video creative check without timestamp evidence | ok | ok | budget 145: allocated 145 + unallocated 0; ad_196@scope_1122 $145: spend 599.76, outcomes 19, secondary 25/340; creative rule ad-limit_795 verified (3 checks) |
| case_128 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 125 + unallocated 0; ad_09@scope_133 $125: spend 814.87, outcomes 91, secondary 35/637 |
| case_129 | PASS | ok | ok | ok | budget 140: allocated 70 + unallocated 70; ad_25@scope_383 $70: spend 108.27, outcomes 11, secondary 6/103 |
| case_131 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_09@scope_1125 $125: spend 815.2, outcomes 200, secondary 10/370 |
| case_132 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_09@scope_1127 $125: spend 790.8, outcomes 170, secondary 20/480; creative rule case_132 verified (1 checks) |
| case_133 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_54@scope_1130 $130: spend 276.24, outcomes 60, secondary 21/114 |
| case_134 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 135: allocated 135 + unallocated 0; ad_148@scope_142 $135: spend 506.16, outcomes 150, secondary 42/642 |
| case_135 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_61@scope_384 $135: spend 388.88, outcomes 68, secondary 32/344 |
| case_138 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 181: allocated 135 + unallocated 46; ad_21@scope_295 $58: spend 112, outcomes 24, secondary 3/51; ad_23@scope_296 $77: spend 112, outcomes 18, secondary 3/48 |
| case_139 | PASS | ok | ok | ok | budget 160: allocated 80 + unallocated 80; ad_42@scope_386 $80: spend 72.82, outcomes 11, secondary 2/27 |
| case_140 | PASS | ok | ok | ok | budget 145: allocated 145 + unallocated 0; ad_113@scope_1133 $145: spend 460.86, outcomes 102, secondary 18/246 |
| case_141 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 135: allocated 135 + unallocated 0; ad_101@scope_387 $135: spend 898.7, outcomes 160, secondary 45/750 |
| case_142 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_127@scope_1136 $160: spend 1563.3, outcomes 330, secondary 45/555 |
| case_143 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 145 + unallocated 0; ad_113@scope_1385 $82: spend 516.95, outcomes 85, secondary 34/442; ad_114@scope_1386 $63: spend 516.95, outcomes 55, secondary 35/470 |
| case_145 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_92@scope_389 $125: spend 1480.87, outcomes 221, secondary 102/1428 |
| case_147 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 130 + unallocated 0; ad_55@scope_391 $130: spend 307.44, outcomes 56, secondary 18/100 |
| case_148 | PASS | ok | ok | ok | budget 120: allocated 60 + unallocated 60; ad_47@scope_722 $60: spend 496.85, outcomes 60, secondary 22/384 |
| case_149 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_131@scope_393 $120: spend 110.51, outcomes 19, secondary 11/151 |
| case_150 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 97 + unallocated 28; ad_50@scope_723 $62: spend 589.2, outcomes 184, secondary 32/544; ad_51@scope_724 $35: spend 626, outcomes 112, secondary 49/903 |
| case_151 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 155 + unallocated 0; ad_124@scope_394 $155: spend 541.24, outcomes 77, secondary 18/300 |
| case_152 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_33@scope_1139 $150: spend 328.55, outcomes 100, secondary 10/165 |
| case_153 | PASS | ok | ok | ok | budget 196: allocated 153 + unallocated 43; ad_54@scope_309 $80: spend 102, outcomes 25, secondary 9/52; ad_55@scope_310 $73: spend 102, outcomes 20, secondary 9/50 |
| case_155 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_123@scope_398 $155: spend 856.88, outcomes 160, secondary 28/488 |
| case_156 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 97 + unallocated 28; ad_09@scope_725 $62: spend 1090.65, outcomes 187, secondary 22/913; ad_11@scope_726 $35: spend 1158.85, outcomes 88, secondary 22/638 |
| case_157 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_98@scope_1141 $130: spend 513.18, outcomes 114, secondary 24/342; creative rule case_157 verified (1 checks) |
| case_158 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_123@scope_1387 $155: spend 996.93, outcomes 220, secondary 44/858 |
| case_160 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_21@scope_1144 $135: spend 1135.4, outcomes 140, secondary 19/475 |
| case_161 | WARN | ok | (warn) request mentions a test but no proposed comparison | ok | budget 125: allocated 125 + unallocated 0; ad_92@scope_208 $125: spend 638.85, outcomes 65, secondary 50/535 |
| case_162 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_75@scope_1146 $155: spend 455.64, outcomes 72, secondary 42/300; creative rule ad-limit_686 verified (4 checks) |
| case_164 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 120 + unallocated 0; ad_01@scope_400 $120: spend 111.83, outcomes 23, secondary 12/129 |
| case_165 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 125 + unallocated 0; ad_135@scope_1388 $72: spend 438.06, outcomes 96, secondary 46/506; ad_136@scope_1389 $53: spend 438.06, outcomes 60, secondary 27/258 |
| case_166 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 145 + unallocated 0; ad_179@scope_223 $145: spend 1050.3, outcomes 225, secondary 63/738 |
| case_168 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 72 + unallocated 73; ad_29@scope_404 $72: spend 558.95, outcomes 60, secondary 24/318 |
| case_169 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_47@scope_733 $120: spend 231.81, outcomes 63, secondary 27/429 |
| case_170 | PASS | ok | ok | ok | budget 140: allocated 140 + unallocated 0; ad_107@scope_1149 $140: spend 427.85, outcomes 90, secondary 0/175 |
| case_171 | WARN | (warn) ad_68@scope_1151 video creative check without timestamp evidence | ok | ok | budget 145: allocated 145 + unallocated 0; ad_68@scope_1151 $145: spend 546.98, outcomes 119, secondary 21/350; creative rule case_171 verified (1 checks) |
| case_172 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 77 + unallocated 78; ad_76@scope_406 $77: spend 533.04, outcomes 44, secondary 72/452 |
| case_173 | PASS | ok | ok | ok | budget 145: allocated 145 + unallocated 0; ad_68@scope_736 $145: spend 929.6, outcomes 210, secondary 40/744 |
| case_175 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_140@scope_742 $130: spend 604.1, outcomes 182, secondary 56/560 |
| case_176 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_41@scope_1154 $160: spend 1205.36, outcomes 195, secondary 39/507 |
| case_177 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_50@scope_408 $125: spend 119.68, outcomes 22, secondary 6/99 |
| case_178 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_46@scope_744 $120: spend 320.44, outcomes 68, secondary 12/252 |
| case_179 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 125 + unallocated 0; ad_09@scope_409 $125: spend 870.39, outcomes 198, secondary 36/600 |
| case_180 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 125 + unallocated 0; ad_50@scope_411 $125: spend 1048.08, outcomes 209, secondary 52/650 |
| case_182 | PASS | ok | ok | ok | budget 196: allocated 133 + unallocated 63; ad_54@scope_307 $60: spend 102, outcomes 25, secondary 9/52; ad_55@scope_308 $73: spend 102, outcomes 20, secondary 9/50 |
| case_183 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_50@scope_749 $125: spend 606.42, outcomes 132, secondary 12/336 |
| case_184 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 155 + unallocated 0; ad_169@scope_196 $155: spend 734.34, outcomes 156, secondary 105/605 |
| case_188 | WARN | ok | ok | (warn) ad_33@scope_1156 passes checks and has room while $32 is unallocated (check creative/placement rules) | budget 150: allocated 118 + unallocated 32; ad_34@scope_1156 $118: spend 539.52, outcomes 128, secondary 32/424; creative rule ad-limit_662 verified (4 checks) |
| case_189 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_139@scope_415 $130: spend 559.38, outcomes 84, secondary 50/60 |
| case_190 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_102@scope_1159 $135: spend 657.76, outcomes 152, secondary 10/230 |
| case_191 | PASS | ok | ok | ok | budget 150: allocated 75 + unallocated 75; ad_118@scope_757 $75: spend 971.3, outcomes 165, secondary 21/441 |
| case_192 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_201@scope_1161 $150: spend 685.71, outcomes 69, secondary 20/315; creative rule ad-limit_826 verified (3 checks) |
| case_193 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_102@scope_1164 $135: spend 596.32, outcomes 152, secondary 13/299 |
| case_195 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 160: allocated 150 + unallocated 10; ad_127@scope_1390 $60: spend 1593.44, outcomes 320, secondary 143/1793; ad_128@scope_1391 $90: spend 1593.44, outcomes 208, secondary 136/1785 |
| case_196 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 160: allocated 160 + unallocated 0; ad_170@scope_198 $160: spend 673.5, outcomes 132, secondary 48/528 |
| case_197 | PASS | ok | ok | ok | budget 155: allocated 142 + unallocated 13; ad_76@scope_417 $142: spend 432.6, outcomes 100, secondary 30/196 |
| case_198 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_81@scope_1167 $160: spend 1255.65, outcomes 315, secondary 30/480 |
| case_199 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_51@scope_419 $125: spend 909.5, outcomes 200, secondary 36/675 |
| case_200 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 160: allocated 160 + unallocated 0; ad_81@scope_200 $160: spend 790.32, outcomes 78, secondary 60/678 |
| case_201 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 160: allocated 115 + unallocated 45; ad_41@scope_760 $80: spend 1242.56, outcomes 224, secondary 84/1190; ad_42@scope_761 $35: spend 1320.16, outcomes 80, secondary 75/1035 |
| case_202 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_09@scope_421 $125: spend 590.05, outcomes 105, secondary 20/520 |
| case_205 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 140 + unallocated 0; ad_63@scope_1392 $85: spend 860.97, outcomes 275, secondary 18/642; ad_64@scope_1393 $55: spend 860.97, outcomes 198, secondary 15/565 |
| case_207 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | (warn) ad_132@scope_1395 passes checks and has room while $15 is unallocated (check creative/placement rules) | budget 120: allocated 105 + unallocated 15; ad_131@scope_1394 $70: spend 733.8, outcomes 126, secondary 30/360; ad_132@scope_1395 $35: spend 733.8, outcomes 90, secondary 30/432 |
| case_208 | PASS | ok | ok | ok | budget 145: allocated 145 + unallocated 0; ad_28@scope_766 $145: spend 737.16, outcomes 132, secondary 10/175 |
| case_209 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_55@scope_425 $130: spend 425.46, outcomes 114, secondary 99/120 |
| case_210 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 62 + unallocated 63; ad_136@scope_427 $62: spend 698.05, outcomes 55, secondary 45/430 |
| case_211 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_51@scope_770 $125: spend 1570.38, outcomes 364, secondary 42/924 |
| case_212 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 112 + unallocated 43; ad_123@scope_772 $77: spend 1233.76, outcomes 176, secondary 66/1056; ad_124@scope_773 $35: spend 1310.87, outcomes 77, secondary 33/726 |
| case_213 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_58@scope_774 $135: spend 209.01, outcomes 57, secondary 30/309 |
| case_214 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_86@scope_778 $120: spend 956.3, outcomes 230, secondary 150/1940 |
| case_215 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_82@scope_781 $160: spend 479.75, outcomes 115, secondary 20/265 |
| case_216 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_195@scope_1169 $160: spend 775.44, outcomes 93, secondary 28/427; creative rule ad-limit_783 verified (2 checks) |
| case_217 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_131@scope_1172 $120: spend 516.88, outcomes 72, secondary 16/192 |
| case_218 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 160: allocated 160 + unallocated 0; ad_81@scope_429 $160: spend 691.2, outcomes 136, secondary 73/730 |
| case_219 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 130 + unallocated 0; ad_13@scope_137 $130: spend 880.16, outcomes 104, secondary 88/1008 |
| case_221 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | (warn) ad_140@scope_1397 passes checks and has room while $15 is unallocated (check creative/placement rules) | budget 130: allocated 115 + unallocated 15; ad_139@scope_1396 $75: spend 717, outcomes 120, secondary 70/765; ad_140@scope_1397 $40: spend 717, outcomes 90, secondary 25/280 |
| case_222 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 125 + unallocated 0; ad_50@scope_171 $125: spend 742.62, outcomes 84, secondary 18/252 |
| case_224 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 120 + unallocated 10; ad_97@scope_1398 $45: spend 880.64, outcomes 160, secondary 24/312; ad_98@scope_1399 $75: spend 880.64, outcomes 104, secondary 35/518 |
| case_225 | PASS | ok | ok | ok | budget 150: allocated 75 + unallocated 75; ad_71@scope_432 $75: spend 67.94, outcomes 10, secondary 9/113 |
| case_226 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 155 + unallocated 0; ad_76@scope_433 $155: spend 485.05, outcomes 85, secondary 68/425 |
| case_227 | PASS | ok | ok | ok | budget 155: allocated 77 + unallocated 78; ad_124@scope_435 $77: spend 94.21, outcomes 12, secondary 6/103 |
| case_228 | WARN | (warn) ad_198@scope_1174 video creative check without timestamp evidence | ok | ok | budget 145: allocated 145 + unallocated 0; ad_198@scope_1174 $145: spend 801.9, outcomes 39, secondary 45/612; creative rule ad-limit_814 verified (2 checks) |
| case_229 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_21@scope_1177 $135: spend 1011.24, outcomes 126, secondary 16/400 |
| case_231 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 140 + unallocated 0; ad_25@scope_438 $140: spend 251.19, outcomes 48, secondary 12/200 |
| case_232 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 135: allocated 67 + unallocated 68; ad_101@scope_440 $67: spend 480.52, outcomes 48, secondary 12/202 |
| case_233 | WARN | ok | (warn) request prices a test but no estimated_cost_usd | ok | budget 215: allocated 171 + unallocated 44; ad_28@scope_301 $96: spend 93, outcomes 26, secondary 4/53; ad_29@scope_302 $75: spend 93, outcomes 21, secondary 4/51 |
| case_234 | PASS | ok | ok | ok | budget 145: allocated 145 + unallocated 0; ad_114@scope_788 $145: spend 1207.7, outcomes 230, secondary 30/450 |
| case_235 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 65 + unallocated 65; ad_55@scope_442 $65: spend 493.1, outcomes 50, secondary 52/288 |
| case_236 | WARN | ok | ok | (warn) ad_12@scope_1179 passes checks and has room while $130 is unallocated (check creative/placement rules); (warn) ad_13@scope_1179 passes checks and has room while $130 is unallocated (check creative/placement rules) | budget 130: allocated 0 + unallocated 130 |
| case_237 | WARN | (warn) ad_23@scope_1181 video creative check without timestamp evidence | ok | ok | budget 135: allocated 135 + unallocated 0; ad_23@scope_1181 $135: spend 554.64, outcomes 108, secondary 12/264; creative rule ad-limit_674 verified (4 checks) |
| case_238 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_97@scope_444 $130: spend 120.13, outcomes 20, secondary 5/69 |
| case_240 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_135@scope_1184 $125: spend 425.6, outcomes 76, secondary 16/160 |
| case_241 | WARN | ok | ok | (warn) ad_210@scope_1186 passes checks and has room while $140 is unallocated (check creative/placement rules); (warn) ad_211@scope_1186 passes checks and has room while $140 is unallocated (check creative/placement rules) | budget 140: allocated 0 + unallocated 140 |
| case_242 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_97@scope_1188 $130: spend 567.63, outcomes 133, secondary 28/378; creative rule case_242 verified (1 checks) |
| case_243 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 155 + unallocated 0; ad_123@scope_447 $155: spend 969.72, outcomes 192, secondary 46/575 |
| case_244 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 140 + unallocated 0; ad_150@scope_146 $140: spend 484.32, outcomes 156, secondary 40/585 |
| case_245 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_33@scope_449 $150: spend 661.25, outcomes 90, secondary 36/472 |
| case_246 | WARN | ok | ok | (warn) ad_206@scope_1190 passes checks and has room while $125 is unallocated (check creative/placement rules); (warn) ad_207@scope_1190 passes checks and has room while $125 is unallocated (check creative/placement rules) | budget 125: allocated 0 + unallocated 125 |
| case_247 | PASS | ok | ok | ok | budget 120: allocated 107 + unallocated 13; ad_132@scope_451 $107: spend 590.1, outcomes 98, secondary 30/426 |
| case_249 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_192@scope_792 $130: spend 593.44, outcomes 28, secondary 16/312; creative rule ad-limit_771 verified (3 checks) |
| case_250 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 130 + unallocated 0; ad_161@scope_175 $130: spend 291.06, outcomes 75, secondary 21/110 |
| case_251 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 160: allocated 160 + unallocated 0; ad_183@scope_235 $160: spend 596.4, outcomes 161, secondary 35/399 |
| case_253 | PASS | ok | ok | ok | budget 145: allocated 145 + unallocated 0; ad_67@scope_453 $145: spend 104.45, outcomes 22, secondary 6/96 |
| case_254 | PASS | ok | ok | ok | budget 160: allocated 80 + unallocated 80; ad_128@scope_454 $80: spend 81.74, outcomes 13, secondary 6/74 |
| case_255 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_61@scope_798 $135: spend 256.68, outcomes 92, secondary 32/324 |
| case_256 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 95 + unallocated 25; ad_86@scope_800 $60: spend 1027.56, outcomes 252, secondary 120/1680; ad_86@scope_801 $35: spend 1091.88, outcomes 144, secondary 72/972 |
| case_257 | PASS | ok | ok | ok | budget 140: allocated 140 + unallocated 0; ad_63@scope_1192 $140: spend 604.38, outcomes 78, secondary 6/360; creative rule case_257 verified (1 checks) |
| case_258 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 105 + unallocated 35; ad_108@scope_802 $70: spend 483.2, outcomes 80, secondary 0/330; ad_108@scope_803 $35: spend 513.4, outcomes 35, secondary 0/330 |
| case_260 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 60 + unallocated 60; ad_47@scope_457 $60: spend 190.41, outcomes 36, secondary 12/226 |
| case_261 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 95 + unallocated 25; ad_05@scope_804 $60: spend 328.35, outcomes 105, secondary 45/480; ad_05@scope_805 $35: spend 348.9, outcomes 60, secondary 55/565 |
| case_263 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 135: allocated 67 + unallocated 68; ad_61@scope_459 $67: spend 314.84, outcomes 44, secondary 36/356 |
| case_264 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 140 + unallocated 0; ad_24@scope_1400 $80: spend 336.12, outcomes 60, secondary 12/261; ad_25@scope_1401 $60: spend 336.12, outcomes 42, secondary 15/264 |
| case_265 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 150: allocated 110 + unallocated 40; ad_33@scope_808 $75: spend 554.58, outcomes 180, secondary 108/1431; ad_34@scope_809 $35: spend 589.23, outcomes 99, secondary 162/2088 |
| case_266 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 100 + unallocated 30; ad_54@scope_810 $65: spend 365.16, outcomes 52, secondary 46/256; ad_55@scope_811 $35: spend 388, outcomes 16, secondary 51/288 |
| case_267 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_47@scope_1194 $120: spend 174.39, outcomes 45, secondary 9/147; creative rule case_267 verified (1 checks) |
| case_268 | WARN | (warn) ad_202@scope_1196 video creative check without timestamp evidence | ok | ok | budget 130: allocated 130 + unallocated 0; ad_202@scope_1196 $130: spend 419.46, outcomes 47, secondary 25/305; creative rule ad-limit_831 verified (3 checks) |
| case_270 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_102@scope_812 $135: spend 936.88, outcomes 105, secondary 21/413 |
| case_272 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_11@scope_463 $125: spend 1718.73, outcomes 195, secondary 39/936 |
| case_273 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_50@scope_1199 $125: spend 2037.12, outcomes 288, secondary 32/720 |
| case_274 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_01@scope_1202 $120: spend 504.15, outcomes 80, secondary 20/220 |
| case_275 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 130 + unallocated 25; ad_76@scope_257 $130: spend 120, outcomes 19, secondary 3/22 |
| case_276 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_46@scope_1204 $120: spend 400.56, outcomes 90, secondary 18/360; creative rule case_276 verified (1 checks) |
| case_277 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_139@scope_1207 $130: spend 432.9, outcomes 96, secondary 24/228 |
| case_281 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 62 + unallocated 63; ad_136@scope_469 $62: spend 522.84, outcomes 44, secondary 36/344 |
| case_282 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_34@scope_471 $150: spend 904.12, outcomes 154, secondary 35/483 |
| case_283 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_41@scope_1210 $160: spend 1349.4, outcomes 195, secondary 39/507 |
| case_285 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_123@scope_1213 $155: spend 817.8, outcomes 190, secondary 17/374 |
| case_287 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_72@scope_1216 $150: spend 331.12, outcomes 60, secondary 12/160 |
| case_288 | PASS | ok | ok | ok | budget 145: allocated 145 + unallocated 0; ad_28@scope_1220 $145: spend 566.5, outcomes 105, secondary 15/225 |
| case_289 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_136@scope_822 $125: spend 298.44, outcomes 96, secondary 32/340 |
| case_290 | PASS | ok | ok | ok | budget 160: allocated 80 + unallocated 80; ad_128@scope_825 $80: spend 1167.48, outcomes 162, secondary 88/1160 |
| case_291 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_128@scope_475 $160: spend 1059.52, outcomes 242, secondary 55/737 |
| case_293 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 120 + unallocated 0; ad_13@scope_291 $60: spend 105, outcomes 23, secondary 4/50; ad_12@scope_292 $60: spend 105, outcomes 18, secondary 4/48 |
| case_294 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 145 + unallocated 0; ad_152@scope_150 $145: spend 621.54, outcomes 162, secondary 33/381 |
| case_295 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_01@scope_828 $120: spend 441.21, outcomes 119, secondary 77/833 |
| case_296 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_124@scope_1402 $155: spend 1090.08, outcomes 192, secondary 28/672 |
| case_297 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_127@scope_831 $160: spend 1494.22, outcomes 238, secondary 154/1876 |
| case_298 | PASS | ok | ok | ok | budget 150: allocated 75 + unallocated 75; ad_34@scope_477 $75: spend 115.66, outcomes 13, secondary 8/100 |
| case_299 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 125 + unallocated 0; ad_135@scope_478 $125: spend 688.24, outcomes 154, secondary 54/450 |
| case_300 | PASS | ok | ok | ok | budget 140: allocated 140 + unallocated 0; ad_107@scope_1223 $140: spend 470.28, outcomes 108, secondary 0/210 |
| case_302 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 150: allocated 150 + unallocated 0; ad_117@scope_229 $150: spend 896.07, outcomes 84, secondary 55/590 |
| case_303 | WARN | ok | ok | (warn) ad_33@scope_1225 passes checks and has room while $150 is unallocated (check creative/placement rules); (warn) ad_34@scope_1225 passes checks and has room while $150 is unallocated (check creative/placement rules) | budget 150: allocated 0 + unallocated 150 |
| case_304 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_124@scope_1227 $155: spend 395.22, outcomes 84, secondary 15/310; creative rule case_304 verified (1 checks) |
| case_305 | WARN | ok | ok | (warn) ad_212@scope_1229 passes checks and has room while $120 is unallocated (check creative/placement rules); (warn) ad_213@scope_1229 passes checks and has room while $120 is unallocated (check creative/placement rules) | budget 120: allocated 0 + unallocated 120 |
| case_306 | PASS | ok | ok | ok | budget 140: allocated 140 + unallocated 0; ad_63@scope_1232 $140: spend 1292.2, outcomes 266, secondary 14/546 |
| case_307 | PASS | ok | ok | ok | budget 160: allocated 151 + unallocated 9; ad_42@scope_480 $151: spend 1041.5, outcomes 130, secondary 60/810 |
| case_308 | PASS | ok | ok | ok | budget 120: allocated 112 + unallocated 8; ad_131@scope_482 $112: spend 617.33, outcomes 70, secondary 16/202 |
| case_309 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 155 + unallocated 0; ad_38@scope_484 $155: spend 1450.96, outcomes 196, secondary 84/1400 |
| case_311 | PASS | ok | ok | ok | budget 120: allocated 60 + unallocated 60; ad_132@scope_486 $60: spend 104.7, outcomes 10, secondary 7/86 |
| case_312 | PASS | ok | ok | ok | budget 145: allocated 145 + unallocated 0; ad_67@scope_838 $145: spend 941.05, outcomes 198, secondary 44/792 |
| case_313 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 160: allocated 160 + unallocated 0; ad_81@scope_1403 $95: spend 1321.46, outcomes 322, secondary 42/630; ad_82@scope_1404 $65: spend 1321.46, outcomes 224, secondary 75/950 |
| case_314 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_139@scope_1235 $130: spend 290.04, outcomes 64, secondary 16/152 |
| case_315 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_117@scope_487 $150: spend 85.12, outcomes 20, secondary 2/28 |
| case_316 | PASS | ok | ok | ok | budget 140: allocated 140 + unallocated 0; ad_25@scope_843 $140: spend 269.55, outcomes 105, secondary 25/500 |
| case_317 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 145 + unallocated 0; ad_151@scope_148 $145: spend 475.56, outcomes 108, secondary 44/504 |
| case_318 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 155 + unallocated 0; ad_154@scope_156 $155: spend 574.98, outcomes 150, secondary 48/696 |
| case_319 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 155 + unallocated 0; ad_37@scope_1405 $92: spend 1084.09, outcomes 133, secondary 28/448; ad_38@scope_1406 $63: spend 1084.09, outcomes 84, secondary 63/1127 |
| case_320 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 150: allocated 140 + unallocated 10; ad_117@scope_1407 $55: spend 349.35, outcomes 110, secondary 10/155; ad_118@scope_1408 $85: spend 349.35, outcomes 75, secondary 15/225 |
| case_322 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 135: allocated 135 + unallocated 0; ad_102@scope_488 $135: spend 1002.1, outcomes 231, secondary 70/875 |
| case_323 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 120 + unallocated 0; ad_05@scope_490 $120: spend 111.83, outcomes 17, secondary 10/104 |
| case_325 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_46@scope_1238 $120: spend 291.36, outcomes 60, secondary 4/98 |
| case_326 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_61@scope_1240 $135: spend 216.54, outcomes 45, secondary 15/183; creative rule case_326 verified (2 checks) |
| case_327 | PASS | ok | ok | ok | budget 120: allocated 60 + unallocated 60; ad_86@scope_492 $60: spend 82.23, outcomes 13, secondary 6/73 |
| case_328 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 150: allocated 150 + unallocated 0; ad_117@scope_1409 $90: spend 751.77, outcomes 198, secondary 18/279; ad_118@scope_1410 $60: spend 751.77, outcomes 135, secondary 27/405 |
| case_329 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_72@scope_493 $150: spend 335.76, outcomes 120, secondary 26/325 |
| case_330 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 135: allocated 102 + unallocated 33; ad_21@scope_848 $67: spend 905.5, outcomes 140, secondary 20/490; ad_23@scope_849 $35: spend 962.1, outcomes 50, secondary 30/490 |
| case_331 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_85@scope_1243 $120: spend 778.61, outcomes 147, secondary 14/224 |
| case_332 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | (warn) ad_47@scope_1412 passes checks and has room while $15 is unallocated (check creative/placement rules) | budget 120: allocated 105 + unallocated 15; ad_46@scope_1411 $70: spend 464.12, outcomes 96, secondary 4/132; ad_47@scope_1412 $35: spend 464.12, outcomes 72, secondary 20/380 |
| case_333 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | (warn) ad_71@scope_1414 passes checks and has room while $15 is unallocated (check creative/placement rules) | budget 150: allocated 135 + unallocated 15; ad_72@scope_1413 $85: spend 677.65, outcomes 130, secondary 30/375; ad_71@scope_1414 $50: spend 677.65, outcomes 100, secondary 15/165 |
| case_334 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 135: allocated 102 + unallocated 33; ad_23@scope_850 $67: spend 1119.43, outcomes 182, secondary 52/988; ad_23@scope_851 $35: spend 1189.5, outcomes 65, secondary 39/637 |
| case_335 | PASS | ok | ok | ok | budget 150: allocated 75 + unallocated 75; ad_34@scope_853 $75: spend 530.74, outcomes 77, secondary 35/490 |
| case_336 | PASS | ok | ok | ok | budget 140: allocated 140 + unallocated 0; ad_63@scope_1246 $140: spend 741.6, outcomes 171, secondary 9/351 |
| case_337 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 140 + unallocated 0; ad_149@scope_144 $140: spend 525.42, outcomes 156, secondary 45/620 |
| case_339 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_50@scope_498 $125: spend 1368.15, outcomes 390, secondary 91/1703 |
| case_340 | PASS | ok | ok | ok | budget 145: allocated 145 + unallocated 0; ad_113@scope_854 $145: spend 902.96, outcomes 152, secondary 32/496 |
| case_342 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_101@scope_860 $135: spend 1006.48, outcomes 152, secondary 65/1165 |
| case_343 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_82@scope_500 $160: spend 683.04, outcomes 128, secondary 48/664 |
| case_346 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_93@scope_504 $125: spend 899.19, outcomes 153, secondary 14/200 |
| case_347 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 155 + unallocated 0; ad_155@scope_158 $155: spend 475.92, outcomes 150, secondary 35/515 |
| case_348 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_33@scope_506 $150: spend 135.61, outcomes 22, secondary 8/108 |
| case_349 | PASS | ok | ok | ok | budget 140: allocated 140 + unallocated 0; ad_25@scope_507 $140: spend 631.08, outcomes 90, secondary 104/130 |
| case_350 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_81@scope_1249 $160: spend 960.57, outcomes 273, secondary 26/416 |
| case_351 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_38@scope_865 $155: spend 743.3, outcomes 190, secondary 28/462 |
| case_352 | WARN | ok | (warn) request prices a test but no estimated_cost_usd | ok | budget 215: allocated 144 + unallocated 71; ad_28@scope_299 $69: spend 93, outcomes 26, secondary 4/53; ad_29@scope_300 $75: spend 93, outcomes 21, secondary 4/51 |
| case_353 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 105 + unallocated 35; ad_107@scope_867 $70: spend 305.07, outcomes 48, secondary 0/216; ad_108@scope_868 $35: spend 324.12, outcomes 21, secondary 0/198 |
| case_354 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_54@scope_1252 $130: spend 394.4, outcomes 80, secondary 28/152 |
| case_355 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 130 + unallocated 0; ad_187@scope_248 $130: spend 425.85, outcomes 120, secondary 55/525 |
| case_358 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 130 + unallocated 0; ad_140@scope_509 $130: spend 496, outcomes 90, secondary 76/90 |
| case_359 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_117@scope_1255 $150: spend 779.13, outcomes 165, secondary 33/396 |
| case_360 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 145 + unallocated 0; ad_68@scope_511 $145: spend 786.76, outcomes 247, secondary 39/650 |
| case_361 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 120 + unallocated 0; ad_85@scope_513 $120: spend 708.62, outcomes 187, secondary 87/870 |
| case_362 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_37@scope_874 $155: spend 684.08, outcomes 120, secondary 40/705 |
| case_364 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_123@scope_1258 $155: spend 1148.28, outcomes 266, secondary 25/550 |
| case_365 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_127@scope_877 $160: spend 1609.58, outcomes 336, secondary 42/658 |
| case_366 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 72 + unallocated 73; ad_29@scope_517 $72: spend 615.8, outcomes 60, secondary 40/530 |
| case_367 | PASS | ok | ok | ok | budget 130: allocated 65 + unallocated 65; ad_12@scope_880 $65: spend 742.91, outcomes 91, secondary 14/217 |
| case_370 | PASS | ok | ok | ok | budget 160: allocated 80 + unallocated 80; ad_42@scope_884 $80: spend 679.84, outcomes 120, secondary 16/328 |
| case_371 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_75@scope_1261 $155: spend 600.88, outcomes 120, secondary 25/175 |
| case_372 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_118@scope_886 $150: spend 979.77, outcomes 209, secondary 33/550 |
| case_374 | PASS | ok | ok | ok | budget 207: allocated 170 + unallocated 37; ad_33@scope_305 $88: spend 100, outcomes 20, secondary 3/47; ad_34@scope_306 $82: spend 100, outcomes 14, secondary 3/44 |
| case_375 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | (warn) ad_114@scope_1416 passes checks and has room while $15 is unallocated (check creative/placement rules) | budget 145: allocated 130 + unallocated 15; ad_113@scope_1415 $82: spend 664.2, outcomes 102, secondary 42/546; ad_114@scope_1416 $48: spend 664.2, outcomes 66, secondary 42/564 |
| case_376 | PASS | ok | ok | ok | budget 140: allocated 140 + unallocated 0; ad_205@scope_1263 $140: spend 362.2, outcomes 46, secondary 0/220; creative rule ad-limit_843 verified (2 checks) |
| case_377 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_13@scope_1266 $130: spend 1414.72, outcomes 320, secondary 39/598 |
| case_378 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 135: allocated 135 + unallocated 0; ad_175@scope_215 $135: spend 637.14, outcomes 162, secondary 40/540 |
| case_379 | WARN | (warn) ad_207@scope_1268 video creative check without timestamp evidence | ok | ok | budget 125: allocated 125 + unallocated 0; ad_207@scope_1268 $125: spend 473.16, outcomes 42, secondary 36/414; creative rule ad-limit_862 verified (2 checks) |
| case_380 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_21@scope_521 $135: spend 538.79, outcomes 56, secondary 106/120 |
| case_382 | WARN | ok | (warn) request mentions a test but no proposed comparison | ok | budget 140: allocated 140 + unallocated 0; ad_107@scope_525 $140: spend 632.03, outcomes 91, secondary 95/100 |
| case_383 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 120 + unallocated 0; ad_85@scope_1417 $70: spend 456.88, outcomes 216, secondary 80/1004; ad_86@scope_1418 $50: spend 456.88, outcomes 168, secondary 48/616 |
| case_384 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_92@scope_1271 $125: spend 1061.7, outcomes 225, secondary 30/480 |
| case_385 | PASS | ok | ok | ok | budget 130: allocated 65 + unallocated 65; ad_98@scope_891 $65: spend 1435.56, outcomes 180, secondary 48/744 |
| case_386 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 140 + unallocated 0; ad_107@scope_1419 $80: spend 434.05, outcomes 125, secondary 0/655; ad_108@scope_1420 $60: spend 434.05, outcomes 95, secondary 0/545 |
| case_387 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_81@scope_892 $160: spend 694.16, outcomes 152, secondary 48/660 |
| case_388 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_216@scope_1273 $120: spend 509.04, outcomes 93, secondary 35/469; creative rule ad-limit_915 verified (1 checks) |
| case_389 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_54@scope_527 $130: spend 187.77, outcomes 45, secondary 60/80 |
| case_390 | PASS | ok | ok | ok | budget 150: allocated 75 + unallocated 75; ad_118@scope_529 $75: spend 82.11, outcomes 11, secondary 4/50 |
| case_391 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_221@scope_1275 $160: spend 664.08, outcomes 82, secondary 24/376; creative rule ad-limit_939 verified (1 checks) |
| case_392 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | (warn) ad_25@scope_1422 passes checks and has room while $15 is unallocated (check creative/placement rules) | budget 140: allocated 125 + unallocated 15; ad_24@scope_1421 $80: spend 797.3, outcomes 140, secondary 16/348; ad_25@scope_1422 $45: spend 797.3, outcomes 98, secondary 30/528 |
| case_393 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 120 + unallocated 0; ad_144@scope_129 $120: spend 464.45, outcomes 130, secondary 55/505 |
| case_394 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_193@scope_896 $130: spend 593.44, outcomes 38, secondary 35/535; creative rule ad-limit_778 verified (2 checks) |
| case_395 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 120 + unallocated 0; ad_86@scope_530 $120: spend 826.54, outcomes 156, secondary 104/1300 |
| case_396 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 95 + unallocated 25; ad_46@scope_898 $60: spend 478.38, outcomes 133, secondary 28/462; ad_47@scope_899 $35: spend 508.27, outcomes 70, secondary 21/434 |
| case_397 | WARN | (warn) ad_209@scope_1277 video creative check without timestamp evidence | ok | ok | budget 160: allocated 160 + unallocated 0; ad_209@scope_1277 $160: spend 791.44, outcomes 75, secondary 32/432; creative rule ad-limit_874 verified (2 checks) |
| case_398 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_135@scope_900 $125: spend 446.95, outcomes 110, secondary 49/504 |
| case_399 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 155 + unallocated 0; ad_123@scope_233 $155: spend 373.4, outcomes 65, secondary 16/242 |
| case_400 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_46@scope_902 $120: spend 631.86, outcomes 108, secondary 24/432 |
| case_401 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 120 + unallocated 0; ad_46@scope_1423 $70: spend 434.04, outcomes 96, secondary 4/132; ad_47@scope_1424 $50: spend 434.04, outcomes 72, secondary 20/380 |
| case_402 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 135 + unallocated 10; ad_67@scope_1425 $52: spend 1622.61, outcomes 231, secondary 44/825; ad_68@scope_1426 $83: spend 1622.61, outcomes 154, secondary 44/902 |
| case_404 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 145 + unallocated 0; ad_67@scope_1427 $87: spend 1137.92, outcomes 168, secondary 32/600; ad_68@scope_1428 $58: spend 1137.92, outcomes 112, secondary 32/656 |
| case_406 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 72 + unallocated 73; ad_114@scope_534 $72: spend 418.5, outcomes 50, secondary 24/321 |
| case_407 | WARN | (warn) ad_50@scope_1279 video creative check without timestamp evidence | ok | ok | budget 125: allocated 125 + unallocated 0; ad_50@scope_1279 $125: spend 686.49, outcomes 77, secondary 21/364; creative rule case_407 verified (1 checks) |
| case_408 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 145 + unallocated 0; ad_114@scope_536 $145: spend 518.4, outcomes 84, secondary 40/500 |
| case_409 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_212@scope_1281 $120: spend 689.43, outcomes 36, secondary 35/357; creative rule ad-limit_898 verified (2 checks) |
| case_411 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 120 + unallocated 0; ad_171@scope_202 $120: spend 640.8, outcomes 168, secondary 66/726 |
| case_412 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 130 + unallocated 0; ad_146@scope_135 $130: spend 880.16, outcomes 192, secondary 64/720 |
| case_413 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_127@scope_1284 $160: spend 923.49, outcomes 198, secondary 27/333 |
| case_414 | PASS | ok | ok | ok | budget 184: allocated 143 + unallocated 41; ad_92@scope_321 $73: spend 92, outcomes 26, secondary 4/53; ad_93@scope_322 $70: spend 92, outcomes 19, secondary 4/49 |
| case_415 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 145 + unallocated 0; ad_166@scope_185 $145: spend 584.94, outcomes 138, secondary 42/636 |
| case_416 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 125 + unallocated 15; ad_107@scope_1429 $80: spend 361.72, outcomes 100, secondary 0/497; ad_108@scope_1430 $45: spend 361.72, outcomes 76, secondary 0/416 |
| case_417 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 140 + unallocated 0; ad_24@scope_540 $140: spend 335.84, outcomes 84, secondary 20/250 |
| case_418 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_72@scope_542 $150: spend 71.84, outcomes 19, secondary 9/119 |
| case_419 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 95 + unallocated 25; ad_01@scope_906 $60: spend 224.19, outcomes 63, secondary 35/370; ad_05@scope_907 $35: spend 238.2, outcomes 36, secondary 22/226 |
| case_421 | PASS | ok | ok | ok | budget 140: allocated 140 + unallocated 0; ad_24@scope_546 $140: spend 107.67, outcomes 20, secondary 7/120 |
| case_422 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_01@scope_547 $120: spend 83.53, outcomes 20, secondary 10/105 |
| case_423 | PASS | ok | ok | ok | budget 140: allocated 70 + unallocated 70; ad_64@scope_909 $70: spend 486, outcomes 90, secondary 12/624 |
| case_424 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 120 + unallocated 0; ad_157@scope_165 $120: spend 544.24, outcomes 108, secondary 28/396 |
| case_425 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_97@scope_1287 $130: spend 951.36, outcomes 168, secondary 48/564 |
| case_426 | PASS | ok | ok | ok | budget 181: allocated 135 + unallocated 46; ad_21@scope_297 $58: spend 112, outcomes 24, secondary 3/51; ad_23@scope_298 $77: spend 112, outcomes 18, secondary 3/48 |
| case_427 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 125 + unallocated 0; ad_185@scope_244 $125: spend 212.49, outcomes 78, secondary 30/276 |
| case_429 | WARN | ok | (warn) request mentions a test but no proposed comparison | ok | budget 140: allocated 0 + unallocated 140 |
| case_430 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 107 + unallocated 38; ad_67@scope_913 $72: spend 1076.18, outcomes 224, secondary 28/602; ad_68@scope_914 $35: spend 1143.38, outcomes 98, secondary 39/663 |
| case_431 | PASS | ok | ok | ok | budget 140: allocated 140 + unallocated 0; ad_24@scope_550 $140: spend 518.95, outcomes 55, secondary 108/126 |
| case_432 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 135: allocated 67 + unallocated 68; ad_23@scope_552 $67: spend 406.6, outcomes 50, secondary 30/495 |
| case_433 | WARN | ok | (warn) request mentions a test but no proposed comparison | ok | budget 140: allocated 110 + unallocated 30; ad_24@scope_253 $110: spend 90, outcomes 17, secondary 1/18 |
| case_434 | PASS | ok | ok | ok | budget 140: allocated 140 + unallocated 0; ad_64@scope_918 $140: spend 1107.47, outcomes 195, secondary 13/494 |
| case_435 | WARN | (warn) ad_220@scope_1289 video creative check without timestamp evidence | ok | ok | budget 160: allocated 160 + unallocated 0; ad_220@scope_1289 $160: spend 664.08, outcomes 110, secondary 32/432; creative rule ad-limit_946 verified (2 checks) |
| case_436 | PASS | ok | ok | ok | budget 145: allocated 72 + unallocated 73; ad_68@scope_920 $72: spend 1344.72, outcomes 156, secondary 52/819 |
| case_437 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 160: allocated 160 + unallocated 0; ad_127@scope_237 $160: spend 652.88, outcomes 112, secondary 64/728 |
| case_438 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 135: allocated 135 + unallocated 0; ad_163@scope_179 $135: spend 597.9, outcomes 156, secondary 72/666 |
| case_440 | PASS | ok | ok | ok | budget 145: allocated 138 + unallocated 7; ad_29@scope_556 $138: spend 447.08, outcomes 64, secondary 20/268 |
| case_441 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 95 + unallocated 25; ad_47@scope_921 $60: spend 206.07, outcomes 57, secondary 8/137; ad_47@scope_922 $35: spend 218.94, outcomes 30, secondary 6/124 |
| case_442 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 100 + unallocated 20; ad_13@scope_293 $42: spend 105, outcomes 23, secondary 4/50; ad_12@scope_294 $58: spend 105, outcomes 18, secondary 4/48 |
| case_443 | PASS | ok | ok | ok | budget 140: allocated 140 + unallocated 0; ad_63@scope_923 $140: spend 986.15, outcomes 231, secondary 18/708 |
| case_444 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 95 + unallocated 25; ad_85@scope_925 $60: spend 562.73, outcomes 147, secondary 91/1190; ad_86@scope_926 $35: spend 597.94, outcomes 84, secondary 42/567 |
| case_446 | PASS | ok | ok | ok | budget 176: allocated 122 + unallocated 54; ad_102@scope_323 $51: spend 106, outcomes 21, secondary 2/48; ad_101@scope_324 $71: spend 106, outcomes 15, secondary 3/45 |
| case_447 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_05@scope_930 $120: spend 259.88, outcomes 84, secondary 27/258 |
| case_448 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_97@scope_1292 $130: spend 822.9, outcomes 140, secondary 40/470 |
| case_449 | WARN | ok | (warn) request mentions a test but no proposed comparison | ok | budget 125: allocated 125 + unallocated 0; ad_173@scope_206 $125: spend 638.85, outcomes 120, secondary 50/545 |
| case_450 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_128@scope_933 $160: spend 523.8, outcomes 105, secondary 35/420 |
| case_451 | WARN | (warn) ad_50@scope_1294 video creative check without timestamp evidence | ok | ok | budget 125: allocated 125 + unallocated 0; ad_50@scope_1294 $125: spend 719.12, outcomes 88, secondary 24/416; creative rule case_451 verified (1 checks) |
| case_452 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_72@scope_1297 $150: spend 488.52, outcomes 96, secondary 24/300; creative rule case_452 verified (1 checks) |
| case_453 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 130 + unallocated 0; ad_98@scope_558 $130: spend 652.8, outcomes 128, secondary 46/575 |
| case_454 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_215@scope_1299 $155: spend 703.52, outcomes 100, secondary 32/536; creative rule ad-limit_910 verified (1 checks) |
| case_455 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_217@scope_1301 $120: spend 509.04, outcomes 69, secondary 35/448; creative rule ad-limit_922 verified (2 checks) |
| case_456 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_194@scope_1303 $160: spend 775.44, outcomes 69, secondary 40/536; creative rule ad-limit_790 verified (2 checks) |
| case_457 | WARN | ok | ok | (warn) ad_167@scope_189 passes checks and has room while $150 is unallocated (check creative/placement rules); (warn) ad_71@scope_189 passes checks and has room while $150 is unallocated (check creative/placement rules) | budget 150: allocated 0 + unallocated 150 |
| case_458 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 125 + unallocated 0; ad_159@scope_169 $125: spend 728.28, outcomes 161, secondary 48/678 |
| case_459 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 110 + unallocated 30; ad_24@scope_1306 $110: spend 74.04, outcomes 14, secondary 2/43 |
| case_460 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_123@scope_935 $155: spend 1253.98, outcomes 286, secondary 63/1092 |
| case_461 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 130 + unallocated 0; ad_97@scope_560 $130: spend 775.4, outcomes 210, secondary 67/670 |
| case_462 | PASS | ok | ok | ok | budget 125: allocated 62 + unallocated 63; ad_11@scope_939 $62: spend 994.18, outcomes 110, secondary 18/711 |
| case_463 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 97 + unallocated 28; ad_92@scope_940 $62: spend 662.3, outcomes 200, secondary 16/240; ad_93@scope_941 $35: spend 703.7, outcomes 110, secondary 9/189 |
| case_464 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_11@scope_943 $125: spend 388.4, outcomes 92, secondary 12/360 |
| case_465 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 145 + unallocated 10; ad_37@scope_1431 $57: spend 1336.8, outcomes 190, secondary 40/640; ad_38@scope_1432 $88: spend 1336.8, outcomes 120, secondary 72/1288 |
| case_466 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 125 + unallocated 0; ad_11@scope_562 $125: spend 809.28, outcomes 153, secondary 30/750 |
| case_467 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_13@scope_945 $130: spend 1320.44, outcomes 209, secondary 54/729 |
| case_468 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_123@scope_947 $155: spend 804.1, outcomes 253, secondary 16/336 |
| case_469 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_37@scope_1309 $155: spend 796.6, outcomes 150, secondary 20/370 |
| case_470 | PASS | ok | ok | ok | budget 135: allocated 0 + unallocated 135 |
| case_471 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 150: allocated 150 + unallocated 0; ad_153@scope_152 $150: spend 981.6, outcomes 184, secondary 64/696 |
| case_472 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 97 + unallocated 28; ad_51@scope_949 $62: spend 553.6, outcomes 184, secondary 36/660; ad_51@scope_950 $35: spend 588.16, outcomes 112, secondary 49/903 |
| case_473 | PASS | ok | ok | ok | budget 155: allocated 77 + unallocated 78; ad_38@scope_952 $77: spend 789.53, outcomes 56, secondary 34/646 |
| case_474 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 155 + unallocated 0; ad_182@scope_231 $155: spend 642.32, outcomes 176, secondary 56/744 |
| case_477 | PASS | ok | ok | ok | budget 130: allocated 116 + unallocated 14; ad_12@scope_568 $116: spend 1183.49, outcomes 187, secondary 55/770 |
| case_479 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 150: allocated 150 + unallocated 0; ad_181@scope_227 $150: spend 1109.88, outcomes 189, secondary 54/618 |
| case_480 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_58@scope_955 $135: spend 392.72, outcomes 76, secondary 28/320 |
| case_481 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 140 + unallocated 0; ad_107@scope_572 $140: spend 283.2, outcomes 76, secondary 7/350 |
| case_482 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 135: allocated 67 + unallocated 68; ad_101@scope_574 $67: spend 540, outcomes 48, secondary 18/303 |
| case_483 | PASS | ok | ok | ok | budget 145: allocated 145 + unallocated 0; ad_67@scope_1312 $145: spend 999.8, outcomes 180, secondary 20/450 |
| case_484 | PASS | ok | ok | ok | budget 140: allocated 140 + unallocated 0; ad_63@scope_957 $140: spend 796.86, outcomes 153, secondary 36/1350 |
| case_485 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_46@scope_1315 $120: spend 383.76, outcomes 80, secondary 6/147 |
| case_486 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 140 + unallocated 0; ad_165@scope_183 $140: spend 614.18, outcomes 189, secondary 24/552 |
| case_487 | PASS | ok | ok | ok | budget 120: allocated 60 + unallocated 60; ad_05@scope_576 $60: spend 89.35, outcomes 11, secondary 8/81 |
| case_488 | WARN | ok | (warn) request mentions a test but no proposed comparison | ok | budget 155: allocated 155 + unallocated 0; ad_75@scope_961 $155: spend 283.92, outcomes 88, secondary 55/352 |
| case_490 | WARN | ok | (warn) request prices a test but no estimated_cost_usd | ok | budget 204: allocated 163 + unallocated 41; ad_75@scope_317 $85: spend 104, outcomes 23, secondary 8/50; ad_76@scope_318 $78: spend 104, outcomes 16, secondary 7/46 |
| case_491 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_132@scope_964 $120: spend 648.76, outcomes 182, secondary 14/196 |
| case_492 | PASS | ok | ok | ok | budget 155: allocated 77 + unallocated 78; ad_124@scope_967 $77: spend 943.32, outcomes 204, secondary 12/276 |
| case_494 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_09@scope_1318 $125: spend 1195.36, outcomes 320, secondary 16/592 |
| case_495 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 120 + unallocated 0; ad_131@scope_1433 $70: spend 546, outcomes 84, secondary 20/240; ad_132@scope_1434 $50: spend 546, outcomes 60, secondary 20/288 |
| case_497 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 145 + unallocated 0; ad_113@scope_581 $145: spend 680.48, outcomes 152, secondary 80/800 |
| case_498 | PASS | ok | ok | ok | budget 145: allocated 72 + unallocated 73; ad_68@scope_583 $72: spend 111.76, outcomes 13, secondary 4/74 |
| case_499 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_41@scope_970 $160: spend 1212.64, outcomes 273, secondary 65/819 |
| case_500 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 130 + unallocated 0; ad_139@scope_1435 $75: spend 875.84, outcomes 168, secondary 70/765; ad_140@scope_1436 $55: spend 875.84, outcomes 126, secondary 35/392 |
| case_501 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 140 + unallocated 0; ad_164@scope_181 $140: spend 516.84, outcomes 162, secondary 12/321 |
| case_502 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_01@scope_1321 $120: spend 341.72, outcomes 64, secondary 16/176 |
| case_503 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 125 + unallocated 0; ad_186@scope_246 $125: spend 324.68, outcomes 104, secondary 44/384 |
| case_505 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 150: allocated 110 + unallocated 40; ad_117@scope_975 $75: spend 587.07, outcomes 162, secondary 33/435; ad_118@scope_976 $35: spend 623.7, outcomes 81, secondary 44/604 |
| case_507 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 155 + unallocated 0; ad_37@scope_586 $155: spend 1142.24, outcomes 209, secondary 88/1100 |
| case_510 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 120 + unallocated 0; ad_132@scope_590 $120: spend 272.1, outcomes 45, secondary 20/250 |
| case_512 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 97 + unallocated 28; ad_11@scope_980 $62: spend 1310.68, outcomes 238, secondary 32/864; ad_11@scope_981 $35: spend 1392.58, outcomes 112, secondary 28/812 |
| case_513 | WARN | ok | ok | (warn) ad_102@scope_1323 passes checks and has room while $135 is unallocated (check creative/placement rules) | budget 135: allocated 0 + unallocated 135 |
| case_514 | PASS | ok | ok | ok | budget 125: allocated 62 + unallocated 63; ad_93@scope_983 $62: spend 811.25, outcomes 132, secondary 72/942 |
| case_515 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 150: allocated 150 + unallocated 0; ad_72@scope_1437 $85: spend 531.88, outcomes 104, secondary 24/300; ad_71@scope_1438 $65: spend 531.88, outcomes 80, secondary 12/132 |
| case_516 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_11@scope_1325 $125: spend 721.8, outcomes 170, secondary 15/510; creative rule case_516 verified (1 checks) |
| case_517 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_33@scope_1328 $150: spend 658.62, outcomes 180, secondary 18/297 |
| case_518 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_127@scope_594 $160: spend 630.14, outcomes 126, secondary 44/572 |
| case_519 | PASS | ok | ok | ok | budget 140: allocated 140 + unallocated 0; ad_24@scope_984 $140: spend 376.56, outcomes 138, secondary 12/189 |
| case_520 | PASS | ok | ok | ok | budget 130: allocated 123 + unallocated 7; ad_13@scope_596 $123: spend 811.3, outcomes 91, secondary 63/798 |
| case_521 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 155 + unallocated 0; ad_75@scope_598 $155: spend 484.15, outcomes 110, secondary 90/500 |
| case_522 | PASS | ok | ok | ok | budget 125: allocated 62 + unallocated 63; ad_93@scope_600 $62: spend 81.98, outcomes 10, secondary 4/52 |
| case_523 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | (warn) ad_86@scope_1440 passes checks and has room while $15 is unallocated (check creative/placement rules) | budget 120: allocated 105 + unallocated 15; ad_85@scope_1439 $70: spend 591.4, outcomes 270, secondary 140/1757; ad_86@scope_1440 $35: spend 591.4, outcomes 210, secondary 60/770 |
| case_525 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 70 + unallocated 70; ad_108@scope_601 $70: spend 273.8, outcomes 52, secondary 0/380 |
| case_526 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 100 + unallocated 30; ad_97@scope_990 $65: spend 903.87, outcomes 154, secondary 33/561; ad_98@scope_991 $35: spend 960.41, outcomes 55, secondary 22/352 |
| case_528 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 130 + unallocated 0; ad_174@scope_211 $130: spend 486.92, outcomes 147, secondary 70/791 |
| case_529 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 97 + unallocated 28; ad_93@scope_994 $62: spend 637, outcomes 200, secondary 69/920; ad_93@scope_995 $35: spend 676.8, outcomes 110, secondary 10/210 |
| case_531 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 140 + unallocated 0; ad_177@scope_219 $140: spend 689.7, outcomes 168, secondary 6/510 |
| case_532 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_11@scope_1441 $125: spend 1261.56, outcomes 192, secondary 24/624 |
| case_533 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 160: allocated 150 + unallocated 10; ad_41@scope_1442 $60: spend 1121.01, outcomes 242, secondary 20/360; ad_42@scope_1443 $90: spend 1121.01, outcomes 165, secondary 39/585 |
| case_534 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_131@scope_1331 $120: spend 678.9, outcomes 90, secondary 20/240 |
| case_535 | PASS | ok | ok | ok | budget 140: allocated 140 + unallocated 0; ad_63@scope_605 $140: spend 99.16, outcomes 21, secondary 3/130 |
| case_536 | WARN | (warn) ad_204@scope_1333 video creative check without timestamp evidence | ok | ok | budget 140: allocated 140 + unallocated 0; ad_204@scope_1333 $140: spend 362.2, outcomes 34, secondary 0/275; creative rule ad-limit_850 verified (2 checks) |
| case_537 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 100 + unallocated 30; ad_55@scope_996 $65: spend 480.15, outcomes 65, secondary 21/135; ad_55@scope_997 $35: spend 510.15, outcomes 20, secondary 51/288 |
| case_538 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_23@scope_999 $135: spend 533.84, outcomes 168, secondary 16/456 |
| case_539 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 120 + unallocated 0; ad_143@scope_127 $120: spend 668.01, outcomes 182, secondary 78/708 |
| case_541 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 130 + unallocated 0; ad_139@scope_250 $130: spend 425.85, outcomes 65, secondary 30/276 |
| case_542 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 140 + unallocated 0; ad_108@scope_606 $140: spend 432.54, outcomes 84, secondary 0/405 |
| case_543 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_85@scope_1003 $120: spend 761.2, outcomes 152, secondary 72/976 |
| case_544 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_117@scope_1006 $150: spend 689.5, outcomes 147, secondary 36/486 |
| case_545 | PASS | ok | ok | ok | budget 130: allocated 65 + unallocated 65; ad_98@scope_608 $65: spend 118.68, outcomes 11, secondary 7/88 |
| case_546 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 107 + unallocated 38; ad_29@scope_1008 $72: spend 362.88, outcomes 88, secondary 16/188; ad_29@scope_1009 $35: spend 385.6, outcomes 52, secondary 12/204 |
| case_547 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_124@scope_1011 $155: spend 673.28, outcomes 208, secondary 16/320 |
| case_548 | PASS | ok | ok | ok | budget 145: allocated 145 + unallocated 0; ad_113@scope_609 $145: spend 638.8, outcomes 180, secondary 35/480 |
| case_550 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 125 + unallocated 0; ad_145@scope_131 $125: spend 864.64, outcomes 154, secondary 42/784 |
| case_551 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 125 + unallocated 0; ad_136@scope_613 $125: spend 307.74, outcomes 51, secondary 26/260 |
| case_552 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 105 + unallocated 35; ad_63@scope_1013 $70: spend 1118.74, outcomes 210, secondary 14/546; ad_64@scope_1014 $35: spend 1188.6, outcomes 84, secondary 14/742 |
| case_553 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 130 + unallocated 0; ad_139@scope_615 $130: spend 386.16, outcomes 84, secondary 45/375 |
| case_554 | PASS | ok | ok | ok | budget 145: allocated 145 + unallocated 0; ad_114@scope_617 $145: spend 689.76, outcomes 144, secondary 84/1200 |
| case_555 | PASS | ok | ok | ok | budget 140: allocated 70 + unallocated 70; ad_64@scope_619 $70: spend 110.92, outcomes 12, secondary 2/100 |
| case_556 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 107 + unallocated 38; ad_28@scope_1015 $72: spend 369.32, outcomes 88, secondary 20/248; ad_29@scope_1016 $35: spend 392.44, outcomes 52, secondary 9/153 |
| case_557 | PASS | ok | ok | ok | budget 125: allocated 62 + unallocated 63; ad_51@scope_1018 $62: spend 1175.07, outcomes 208, secondary 31/558 |
| case_559 | PASS | ok | ok | ok | budget 125: allocated 62 + unallocated 63; ad_51@scope_622 $62: spend 115.06, outcomes 13, secondary 5/88 |
| case_561 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 145 + unallocated 0; ad_67@scope_187 $145: spend 641.41, outcomes 98, secondary 49/672 |
| case_562 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 130 + unallocated 0; ad_54@scope_623 $130: spend 324.76, outcomes 76, secondary 78/390 |
| case_565 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_184@scope_239 $120: spend 615.9, outcomes 110, secondary 50/570 |
| case_567 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_37@scope_1025 $155: spend 1049.22, outcomes 126, secondary 36/783 |
| case_568 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_09@scope_627 $125: spend 95.06, outcomes 21, secondary 4/135 |
| case_569 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_51@scope_1444 $125: spend 921.05, outcomes 208, secondary 39/806 |
| case_570 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_12@scope_1335 $130: spend 732.08, outcomes 104, secondary 21/322; creative rule ad-limit_632 verified (3 checks) |
| case_571 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 135: allocated 67 + unallocated 68; ad_23@scope_628 $67: spend 528, outcomes 60, secondary 30/495 |
| case_572 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_131@scope_1337 $120: spend 457.8, outcomes 54, secondary 24/306; creative rule case_572 verified (1 checks) |
| case_573 | PASS | ok | ok | ok | budget 145: allocated 145 + unallocated 0; ad_113@scope_1340 $145: spend 869.64, outcomes 204, secondary 36/492 |
| case_574 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_33@scope_1027 $150: spend 618.48, outcomes 136, secondary 16/280 |
| case_575 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 150: allocated 110 + unallocated 40; ad_34@scope_1029 $75: spend 521.36, outcomes 160, secondary 32/376; ad_34@scope_1030 $35: spend 553.92, outcomes 88, secondary 108/1392 |
| case_576 | PASS | ok | ok | ok | budget 135: allocated 67 + unallocated 68; ad_61@scope_1032 $67: spend 465.85, outcomes 65, secondary 35/380 |
| case_577 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 125: allocated 125 + unallocated 0; ad_51@scope_630 $125: spend 1191.36, outcomes 168, secondary 72/1200 |
| case_578 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 70 + unallocated 70; ad_108@scope_632 $70: spend 265.64, outcomes 52, secondary 0/380 |
| case_579 | PASS | ok | ok | ok | budget 140: allocated 140 + unallocated 0; ad_210@scope_1342 $140: spend 558.46, outcomes 92, secondary 17/289; creative rule ad-limit_886 verified (1 checks) |
| case_580 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 160: allocated 160 + unallocated 0; ad_82@scope_634 $160: spend 1198.68, outcomes 144, secondary 96/1200 |
| case_581 | WARN | (warn) ad_67@scope_1344 video creative check without timestamp evidence | ok | ok | budget 145: allocated 145 + unallocated 0; ad_67@scope_1344 $145: spend 609.76, outcomes 136, secondary 24/480; creative rule case_581 verified (2 checks) |
| case_582 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_72@scope_1347 $150: spend 337.76, outcomes 60, secondary 12/160 |
| case_584 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 160: allocated 115 + unallocated 45; ad_42@scope_1033 $80: spend 948.09, outcomes 154, secondary 43/688; ad_42@scope_1034 $35: spend 1007.38, outcomes 55, secondary 35/483 |
| case_585 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 150: allocated 110 + unallocated 40; ad_118@scope_1035 $75: spend 838.11, outcomes 234, secondary 22/330; ad_118@scope_1036 $35: spend 890.5, outcomes 117, secondary 55/755 |
| case_586 | WARN | ok | (warn) request mentions a test but no proposed comparison | ok | budget 155: allocated 139 + unallocated 16; ad_75@scope_638 $139: spend 454.8, outcomes 96, secondary 65/415 |
| case_587 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_58@scope_1351 $135: spend 338.94, outcomes 90, secondary 30/288 |
| case_588 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_218@scope_1353 $125: spend 518.14, outcomes 69, secondary 23/322; creative rule ad-limit_934 verified (2 checks) |
| case_589 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_50@scope_1037 $125: spend 1646.88, outcomes 352, secondary 49/945 |
| case_590 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 120: allocated 120 + unallocated 0; ad_131@scope_640 $120: spend 397.12, outcomes 80, secondary 21/210 |
| case_591 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 112 + unallocated 43; ad_124@scope_1039 $77: spend 1281.28, outcomes 176, secondary 27/486; ad_124@scope_1040 $35: spend 1361.36, outcomes 77, secondary 32/704 |
| case_592 | WARN | ok | (warn) request prices a test but no estimated_cost_usd | ok | budget 204: allocated 147 + unallocated 57; ad_75@scope_315 $69: spend 104, outcomes 23, secondary 8/50; ad_76@scope_316 $78: spend 104, outcomes 16, secondary 7/46 |
| case_593 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_139@scope_1041 $130: spend 248.28, outcomes 66, secondary 42/411 |
| case_595 | WARN | ok | ok | (warn) ad_71@scope_1355 passes checks and has room while $150 is unallocated (check creative/placement rules); (warn) ad_72@scope_1356 passes checks and has room while $150 is unallocated (check creative/placement rules) | budget 150: allocated 0 + unallocated 150 |
| case_596 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_41@scope_162 $160: spend 582.48, outcomes 80, secondary 48/552 |
| case_597 | PASS | ok | ok | ok | budget 125: allocated 62 + unallocated 63; ad_11@scope_642 $62: spend 87.76, outcomes 12, secondary 4/113 |
| case_598 | PASS | ok | ok | ok | budget 207: allocated 142 + unallocated 65; ad_33@scope_303 $60: spend 100, outcomes 20, secondary 3/47; ad_34@scope_304 $82: spend 100, outcomes 14, secondary 3/44 |
| case_599 | PASS | ok | ok | ok | budget 135: allocated 135 + unallocated 0; ad_58@scope_1358 $135: spend 581.98, outcomes 105, secondary 42/434; creative rule case_599 verified (2 checks) |
| case_600 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 130 + unallocated 10; ad_63@scope_1445 $50: spend 983.58, outcomes 325, secondary 21/749; ad_64@scope_1446 $80: spend 983.58, outcomes 234, secondary 18/678 |
| case_601 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_13@scope_1361 $130: spend 732.72, outcomes 160, secondary 24/368 |
| case_602 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_131@scope_1047 $120: spend 384.1, outcomes 110, secondary 10/205 |
| case_603 | PASS | ok | ok | ok | budget 145: allocated 145 + unallocated 0; ad_67@scope_1050 $145: spend 430.25, outcomes 85, secondary 50/935 |
| case_604 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_71@scope_644 $150: spend 165.21, outcomes 42, secondary 15/225 |
| case_605 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 107 + unallocated 38; ad_68@scope_1053 $72: spend 1060.36, outcomes 224, secondary 42/770; ad_68@scope_1054 $35: spend 1126.58, outcomes 98, secondary 56/952 |
| case_606 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_50@scope_1364 $125: spend 1320.5, outcomes 180, secondary 12/270 |
| case_607 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_37@scope_1367 $155: spend 903.21, outcomes 165, secondary 22/407 |
| case_608 | PASS | ok | ok | ok | budget 145: allocated 145 + unallocated 0; ad_29@scope_1056 $145: spend 771, outcomes 156, secondary 52/696 |
| case_609 | PASS | ok | ok | ok | budget 130: allocated 65 + unallocated 65; ad_140@scope_646 $65: spend 106.09, outcomes 12, secondary 11/112 |
| case_610 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_123@scope_1369 $155: spend 518.72, outcomes 112, secondary 18/360; creative rule case_610 verified (1 checks) |
| case_611 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_135@scope_1058 $125: spend 297.16, outcomes 80, secondary 12/116 |
| case_612 | PASS | ok | ok | ok | budget 145: allocated 145 + unallocated 0; ad_197@scope_1371 $145: spend 599.76, outcomes 26, secondary 24/372; creative rule ad-limit_802 verified (2 checks) |
| case_613 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 145: allocated 145 + unallocated 0; ad_180@scope_225 $145: spend 783.37, outcomes 175, secondary 84/896 |
| case_614 | WARN | (warn) ad_21@scope_1373 video creative check without timestamp evidence | ok | (warn) ad_23@scope_1373 passes checks and has room while $19 is unallocated (check creative/placement rules) | budget 135: allocated 116 + unallocated 19; ad_21@scope_1373 $116: spend 770.24, outcomes 144, secondary 24/480; creative rule ad-limit_680 verified (3 checks) |
| case_617 | PASS | ok | ok | ok | budget 125: allocated 125 + unallocated 0; ad_92@scope_1066 $125: spend 642.24, outcomes 162, secondary 46/621 |
| case_618 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 160: allocated 160 + unallocated 0; ad_41@scope_1447 $95: spend 1671.74, outcomes 308, secondary 28/504; ad_42@scope_1448 $65: spend 1671.74, outcomes 210, secondary 70/1050 |
| case_619 | PASS | ok | ok | ok | budget 160: allocated 80 + unallocated 80; ad_82@scope_647 $80: spend 106.89, outcomes 12, secondary 7/93 |
| case_620 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 105 + unallocated 35; ad_64@scope_1068 $70: spend 700.8, outcomes 120, secondary 24/920; ad_64@scope_1069 $35: spend 744.56, outcomes 48, secondary 8/424 |
| case_621 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_85@scope_648 $120: spend 98.05, outcomes 22, secondary 8/113 |
| case_622 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_97@scope_1070 $130: spend 1642.35, outcomes 315, secondary 45/735 |
| case_624 | PASS | ok | ok | ok | budget 150: allocated 150 + unallocated 0; ad_117@scope_1074 $150: spend 1059.12, outcomes 180, secondary 72/945 |
| case_625 | WARN | ok | (warn) request mentions a test but no proposed comparison | (warn) ad_75@scope_1375 passes checks and has room while $27 is unallocated (check creative/placement rules) | budget 155: allocated 128 + unallocated 27; ad_76@scope_1375 $128: spend 376.3, outcomes 60, secondary 29/203; creative rule ad-limit_692 verified (3 checks) |
| case_626 | PASS | ok | ok | ok | budget 160: allocated 160 + unallocated 0; ad_81@scope_649 $160: spend 589.6, outcomes 96, secondary 64/800 |
| case_627 | WARN | (warn) ad_203@scope_1377 video creative check without timestamp evidence | ok | ok | budget 130: allocated 130 + unallocated 0; ad_203@scope_1377 $130: spend 419.46, outcomes 64, secondary 24/294; creative rule ad-limit_838 verified (2 checks) |
| case_628 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 160: allocated 150 + unallocated 10; ad_81@scope_1449 $60: spend 898.9, outcomes 230, secondary 35/525; ad_82@scope_1450 $90: spend 898.9, outcomes 160, secondary 48/608 |
| case_629 | WARN | ok | (warn) request mentions a test but no proposed comparison | ok | budget 155: allocated 77 + unallocated 78; ad_76@scope_1078 $77: spend 290.96, outcomes 64, secondary 44/292 |
| case_631 | WARN | ok | (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 130: allocated 130 + unallocated 0; ad_97@scope_1451 $80: spend 642.6, outcomes 120, secondary 18/234; ad_98@scope_1452 $50: spend 642.6, outcomes 78, secondary 30/444 |
| case_632 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 155: allocated 155 + unallocated 0; ad_168@scope_194 $155: spend 461.32, outcomes 104, secondary 72/420 |
| case_634 | PASS | ok | ok | ok | budget 155: allocated 155 + unallocated 0; ad_37@scope_653 $155: spend 94.36, outcomes 19, secondary 6/97 |
| case_635 | PASS | ok | ok | ok | budget 130: allocated 130 + unallocated 0; ad_139@scope_654 $130: spend 106.94, outcomes 21, secondary 10/95 |
| case_638 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 150: allocated 150 + unallocated 0; ad_188@scope_1453 $150: spend 115.62, outcomes 27, secondary 9/107 |
| case_639 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 150: allocated 150 + unallocated 0; ad_188@scope_1455 $150: spend 115.62, outcomes 27, secondary 9/107 |
| case_640 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_189@scope_1458 $120: spend 706.79, outcomes 196, secondary 77/847 |
| case_641 | PASS | ok | ok | ok | budget 120: allocated 120 + unallocated 0; ad_190@scope_1460 $120: spend 723.84, outcomes 224, secondary 80/904 |
| case_642 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 140 + unallocated 0; ad_107@scope_1462 $140: spend 112.7, outcomes 14, secondary 1/101 |
| case_643 | WARN | ok | (warn) request mentions a test but no proposed comparison; (warn) request is about the creative but creative_recommendations_json is empty | ok | budget 140: allocated 140 + unallocated 0; ad_107@scope_1464 $140: spend 112.7, outcomes 14, secondary 1/101 |
