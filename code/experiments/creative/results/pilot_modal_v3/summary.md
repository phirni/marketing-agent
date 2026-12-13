# Production-path pilot (modal-api)

| rule type | n | correct | FALSE PASS | false fail | unknown |
|---|---|---|---|---|---|
| silent_cut | 2 | 2 | 0 | 0 | 0 |
| visual_cue_in_window | 4 | 2 | 1 | 1 | 0 |
| brief_visual_cue_in_window | 4 | 4 | 0 | 0 | 0 |
| artwork_text | 1 | 1 | 0 | 0 | 0 |
| ALL | 11 | 9 | 1 | 1 | 0 |

Live model calls: 7; input tokens 62099; output tokens 3343; median latency 3.51 s

## Per rule

- **cadbury_21 / case_237** (silent_cut, window (0.0, 6.059)): expected fail, got fail
  - audio_silent 'the cut' [played] -> fail via python-ffmpeg: audio peaks at 0 dB in 0.00-6.06 s
  - onscreen_text_present 'the gift promise' [opening] -> pass via gemini:C4: The text 'Send a free gift secretly' is displayed on the purple board held by the presenter. at 1.00-4.50s
  - onscreen_text_present 'the Cadbury Secret Santa search line' [opening] -> pass via gemini:C4: The text 'Cadbury Secret Santa' is clearly visible on the top sign and the window blind. at 0.00-6.00s
  - visual_absent 'a live performer' [opening] -> pass via gemini:C4: A live person is visible acting as a postal worker, but there is no indication of a live performer.
- **cadbury_21 / case_614** (visual_cue_in_window, window (0.0, 6.059)): expected pass, got pass
  - visual_present 'the physical Postal Service sign' [played] -> pass via gemini:C4: The physical sign above the window reads 'Postal Service'. at 0.00-6.00s
  - visual_present 'the presenter's purple gift message board' [played] -> pass via gemini:C4: The presenter is holding a purple message board with white text. at 1.00-4.50s
  - visual_present 'a presenter (a person, not just a hand)' [played] -> pass via gemini:C4: A male postal worker is visible standing behind the counter holding a sign. at 0.50-4.50s
  - visual_absent 'an animated-only card' [played] -> pass via gemini:C4: The video features a live-action scene rather than an animated-only card.
- **cadbury_23 / case_237** (silent_cut, window (0.0, 10.005)): expected pass, got pass
  - audio_silent 'the cut' [played] -> pass via python-ffmpeg: no audio above -50 dB in 0.00-10.01 s (peak -91 dB)
  - onscreen_text_present 'the gift promise' [opening] -> pass via gemini:C4: The text 'Send a free gift secretly to someone special.' appears at the top of the screen starting from 0.25s. at 0.25-10.01s
  - onscreen_text_present 'the Cadbury Secret Santa search line' [opening] -> pass via gemini:C4: The text 'Search Cadbury Secret Santa' is clearly visible at the bottom of the screen in all frames. at 0.00-10.01s
  - visual_absent 'a live performer' [opening] -> pass via gemini:C4: The video consists entirely of animated graphics and text; no live human performers are visible.
- **cadbury_23 / case_614** (visual_cue_in_window, window (0.0, 10.005)): expected fail, got fail
  - visual_present 'the physical Postal Service sign' [played] -> fail via gemini:C4: There is no physical Postal Service sign visible in any of the frames.
  - visual_present 'the presenter's purple gift message board' [played] -> fail via gemini:C4: There is no physical gift message board shown in the video.
  - visual_present 'a presenter (a person, not just a hand)' [played] -> fail via gemini:C4: No human presenter is shown in the video; only an animated Santa Claus graphic is present.
  - visual_absent 'an animated-only card' [played] -> fail via gemini:C4: The entire video is an animated graphic card featuring text and a moving Santa Claus illustration. at 0.00-10.01s
- **hershey_209 / case_86** (brief_visual_cue_in_window, window (0.0, 3.1)): expected fail, got fail
  - visual_present 'a train rider visibly holding the bar' [played] -> fail via gemini:C4: While the background suggests a train interior and people are visible at 3.00s, no person is visibly holding the bar in those shots.
  - visual_absent 'an isolated pack shot (product without a person holding it)' [played] -> pass via gemini:C4: The product is shown being held by a hand in all frames where it appears.
- **hershey_209 / case_397** (brief_visual_cue_in_window, window (0.0, 3.1)): expected pass, got pass
  - visual_present 'a legible Salted Caramel Creme wrapper' [opening] -> pass via gemini:C4: The wrapper text 'Salted Caramel Creme' is clearly legible on the bar held in the hand. at 0.00-1.25s
  - visual_absent 'a lifestyle shot with an uncertain or illegible flavor label' [played] -> pass via gemini:C4: All flavor labels shown on the wrappers, including 'Affogato', are clearly legible.
- **sbux_192 / case_249** (brief_visual_cue_in_window, window (0.0, 3.9)): expected pass, got pass
  - max_played_seconds 'played footage duration' [played] -> pass via python: played 0.00-3.90 s = 3.90 s vs max 4 s
  - onscreen_text_present 'the order-ahead message' [played] -> pass via gemini:C4: The on-screen text 'Order ahead in the app' is clearly visible in the frames from 2.50 s to 3.80 s. at 2.50-3.80s
- **sbux_192 / case_394** (brief_visual_cue_in_window, window (0.0, 3.9)): expected fail, got fail
  - visual_present 'a visible working pickup-time selector' [played] -> fail via gemini:C4: No pickup-time selector is visible in any frame; the video only shows a person holding a drink and a hand holding a phone without a visible app interface.
  - media_type 'video' [played] -> pass via python: served media is video
- **renault_75 / case_625** (artwork_text, window None): expected fail, got fail
  - cta_equals 'button label' [played] -> fail via python: served CTA is 'Learn More'
  - visual_present 'the exact E-Tech Electric trim visible in the artwork itself' [played] -> fail via gemini:C: The text on the vehicle and in the image reads 'KANGOO VAN' and 'RENAULT KANGOO VAN', with no mention of 'E-Tech Electric'.
  - onscreen_text_present 'the participating-dealer invitation' [played] -> fail via gemini:C: The only on-screen text visible is 'RENAULT KANGOO VAN' and 'KANGOO VAN'; there is no text inviting participation from a dealer.
- **jbl_200 / case_71** (visual_cue_in_window, window (0.4, 4.4)): expected pass, got fail
  - visual_present 'forward-facing outdoor running footage' [played] -> fail via gemini:C4: The camera is positioned in front of the runner facing backward at her, rather than a forward-facing perspective of the path ahead.
  - visual_present 'outdoor setting' [played] -> pass via gemini:C4: The background shows an outdoor residential street with houses, trees, and a clear sky. at 0.40-4.40s
  - visual_present 'a person running (not just a hand)' [played] -> pass via gemini:C4: A full person is visible running down a residential street throughout the entire clip. at 0.40-4.40s
  - onscreen_text_present 'the training caption' [played] -> pass via gemini:C4: The on-screen text 'Signed up for a 5K with my runner sister... accidentally joined training camp' is visible throughout the clip. at 0.40-4.40s
  - visual_absent 'a fit-only side profile shot' [played] -> pass via gemini:C4: The video shows a medium shot of the person running and talking to the camera, rather than a dedicated close-up side profile shot focused solely on the fit.
- **jbl_200 / case_192** (visual_cue_in_window, window (0.4, 4.4)): expected fail, got pass
  - visual_present 'side-on (profile) camera angle of the wearer' [played] -> pass via gemini:C4: The camera captures the wearer primarily from a side-on or three-quarter profile angle as she runs. at 0.40-4.40s
  - visual_present 'blue open-ear clip visible on the ear' [played] -> pass via gemini:C4: A blue open-ear clip is clearly visible attached to the person's ear in all frames. at 0.40-4.40s
  - visual_present 'a person wearing the clip (not just a hand)' [played] -> pass via gemini:C4: The full person is visible wearing the blue clip on her ear while running. at 0.40-4.40s
  - visual_present 'the wearer in motion' [played] -> pass via gemini:C4: The wearer is shown in continuous motion, running down the street. at 0.40-4.40s
