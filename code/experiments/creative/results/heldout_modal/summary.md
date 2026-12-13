# Production-path pilot (modal-api)

| rule type | n | correct | FALSE PASS | false fail | unknown |
|---|---|---|---|---|---|
| heldout:compliance/motion/late_cta | 2 | 2 | 0 | 0 | 0 |
| heldout:compliance/motion/audio/late_cta | 2 | 2 | 0 | 0 | 0 |
| heldout:compliance/motion | 2 | 2 | 0 | 0 | 0 |
| heldout:compliance | 2 | 2 | 0 | 0 | 0 |
| heldout:compliance/late_cta | 2 | 2 | 0 | 0 | 0 |
| heldout:compliance/late_cta/audio | 2 | 2 | 0 | 0 | 0 |
| heldout:compliance/image/copy_vs_pixels | 3 | 3 | 0 | 0 | 0 |
| ALL | 15 | 15 | 0 | 0 | 0 |

Live model calls: 10; input tokens 62718; output tokens 4424; median latency 2.09 s

## Per rule

- **sbux_193 / case_249** (heldout:compliance/motion/late_cta, window (0.0, 10.005)): expected fail, got fail
  - max_played_seconds 'maximum played footage duration' [played] -> fail via python: played 0.00-10.01 s = 10.01 s vs max 4 s
  - text_anywhere 'order-ahead message' [played] -> pass via gemini:C4: The text 'Order ahead in the app' is displayed on screen. at 2.50-4.50s
- **sbux_193 / case_394** (heldout:compliance/motion/late_cta, window (0.0, 10.005)): expected pass, got pass
  - visual_present 'a working pickup-time selector visible in the creative' [played] -> pass via gemini:C4: A UI element labeled 'Pickup time' with a dropdown menu showing options like 'ASAP in 3-6 mins' and '11:10-11:15' is visible on screen. at 5.00-7.50s
  - media_type 'full-length presentation video' [played] -> pass via python: served media is video
- **jbl_201 / case_71** (heldout:compliance/motion/audio/late_cta, window (31.7, 35.8)): expected fail, got fail
  - theme_match 'forward-facing outdoor running footage (training-story version)' [played] -> pass via model-shot-log+python: shot log: three_quarter/toward_camera at 31.70-31.70s, 35.20-35.70s
  - visual_absent 'fit-only side profile of the runner' [played] -> fail via model-shot-log+python: shot log: side_profile at 32.70-33.20s, 33.45-34.70s
  - text_anywhere 'training caption' [played] -> fail via gemini:C4: There is no training caption visible on the screen, nor does the ad copy contain a specific training caption.
- **jbl_201 / case_192** (heldout:compliance/motion/audio/late_cta, window (31.7, 35.8)): expected pass, got pass
  - visual_present 'side-on (profile) camera angle of the wearer' [played] -> pass via model-shot-log+python: shot log: side_profile at 32.70-33.20s, 33.45-34.70s
  - visual_present 'blue open-ear clip visible on the ear' [played] -> pass via gemini:C4: A blue open-ear clip is clearly visible on the ear of the wearer in the close-up shots at 31.70s and 33.45s-34.70s. at 31.70-31.70s, 33.45-34.70s
  - visual_present 'wearer in motion' [played] -> pass via gemini:C4: The individuals are actively moving, running, and walking down the street throughout the entire clip. at 31.70-35.70s
- **hershey_208 / case_86** (heldout:compliance/motion, window (0.0, 3.1)): expected pass, got pass
  - visual_present 'a train rider visibly holding the bar' [played] -> pass via gemini:C4: The woman is standing inside a subway train car holding the Hershey's bar in her hand. at 0.00-1.25s, 3.00-3.10s
  - visual_absent 'an isolated pack shot with no person' [played] -> pass via gemini:C4: The product is only shown being held by a person or being eaten; there is no isolated pack shot without a person.
- **hershey_208 / case_397** (heldout:compliance/motion, window (0.0, 3.1)): expected fail, got fail
  - onscreen_text_present '"Salted Caramel Creme" wrapper label legible in the artwork' [opening] -> fail via gemini:C4: The wrapper text visible at 0.75s and 1.00s reads 'HERSHEY'S' followed by illegible smaller text; the words 'Salted Caramel Creme' are not legible.
  - visual_absent 'flavor label that is uncertain or illegible' [played] -> fail via gemini:C4: While the brand name 'HERSHEY'S' is clear, the specific flavor text printed directly below it on the wrapper is blurry and illegible. at 0.75-1.25s
- **att_196 / case_127** (heldout:compliance, window (1.7, 5.4)): expected pass, got pass
  - theme_match 'unpriced bring-your-own-phone creative' [played] -> pass via gemini:C4: The ad copy mentions checking 'unlocked phones' and the visuals show a hand holding multiple unlocked phones, with no pricing information presented anywhere. at 1.70-5.40s
  - text_anywhere '"Same phones" proposition' [played] -> pass via gemini:C4: The text 'Same phones.' is clearly visible on screen throughout the video, and the phrase is also present in the ad copy. at 1.70-5.40s
- **att_196 / case_612** (heldout:compliance, window (1.7, 5.4)): expected fail, got fail
  - onscreen_text_present 'starting monthly price legible on screen' [played] -> fail via gemini:C4: There is no text indicating a starting monthly price visible on the screen in any of the frames.
  - onscreen_text_present 'four-line qualifier legible on screen' [played] -> fail via gemini:C4: The phrase 'four lines' appears in the ad copy, but there is no corresponding text visible on the screen in any of the frames.
- **att_197 / case_127** (heldout:compliance/late_cta, window (7.2, 11.6)): expected fail, got fail
  - theme_match 'unpriced bring-your-own-phone creative' [played] -> pass via gemini:C4: The ad copy mentions 'unlocked phones' and the visuals show people holding various existing phones, with no new devices or device prices shown. at 7.20-11.50s
  - text_anywhere '"Same phones" proposition' [played] -> fail via gemini:C4: The phrase 'Same phones' does not appear in the ad copy or in the on-screen text.
- **att_197 / case_612** (heldout:compliance/late_cta, window (7.2, 11.6)): expected pass, got pass
  - onscreen_text_present 'starting monthly price legible on screen' [played] -> pass via gemini:C4: The text '$25 mo per line' is clearly visible on screen. at 7.70-11.50s
  - onscreen_text_present 'four-line qualifier legible on screen' [played] -> pass via gemini:C4: The text 'for 4 lines' is clearly visible below the price. at 8.20-11.50s
- **samsung_194 / case_216** (heldout:compliance/late_cta/audio, window (7.8, 12.0)): expected fail, got fail
  - theme_match 'cast-led opening version of the teaser' [played] -> fail via gemini:C4: The video focuses on a user demonstrating a software feature on the device rather than presenting a cast-led narrative opening.
  - onscreen_text_present '"Samsung presents" introduction' [played] -> fail via gemini:C4: The text 'Samsung presents' does not appear anywhere in the provided frames.
- **samsung_194 / case_456** (heldout:compliance/late_cta/audio, window (7.8, 12.0)): expected pass, got pass
  - visual_present 'a Fold8 screen visible in the creative' [played] -> pass via gemini:C4: The screen of the Galaxy Z Fold8 is visible throughout the sequence, first showing a lock screen clock and then a home screen. at 7.80-11.30s
  - onscreen_text_present '"Quick Share" label legible on the Fold8 screen in the artwork itself' [played] -> pass via gemini:C4: The text 'Quick Share' is clearly legible in the top left corner of the screen on the unfolded device. at 9.05-11.30s
- **renault_76 / case_625** (heldout:compliance/image/copy_vs_pixels, window None): expected pass, got pass
  - cta_equals 'Book Now button label' [played] -> pass via python: served CTA is 'Book Now'
  - visual_present 'exact E-Tech Electric trim visible in the artwork itself' [played] -> pass via gemini:C: The text 'E-TECH ELECTRIC' is clearly visible in the top left corner of the image.
  - text_anywhere 'participating-dealer invitation' [played] -> pass via gemini:C: The ad copy contains the phrase 'with a participating Renault dealer'.
- **apple_214 / case_93** (heldout:compliance/image/copy_vs_pixels, window None): expected pass, got pass
  - visual_present 'dark device hero' [played] -> pass via gemini:C: The image features a dark-colored smartphone as the main subject.
  - visual_absent 'silver-device front-and-back render' [played] -> pass via gemini:C: While the image shows both the front and back of the device, the finish is dark, not silver.
- **apple_214 / case_454** (heldout:compliance/image/copy_vs_pixels, window None): expected fail, got fail
  - visual_present 'light silver device hero finish visible in the creative' [played] -> fail via gemini:C: The device shown has a dark, black finish, not a light silver finish.
