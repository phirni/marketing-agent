# Production-path pilot (modal-api)

| rule type | n | correct | FALSE PASS | false fail | unknown |
|---|---|---|---|---|---|
| silent_cut | 2 | 2 | 0 | 0 | 0 |
| visual_cue_in_window | 4 | 3 | 0 | 1 | 0 |
| brief_visual_cue_in_window | 4 | 3 | 1 | 0 | 0 |
| artwork_text | 1 | 1 | 0 | 0 | 0 |
| ALL | 11 | 9 | 1 | 1 | 0 |

Live model calls: 6; input tokens 62030; output tokens 3037; median latency 2.63 s

## Per rule

- **cadbury_21 / case_237** (silent_cut, window (0.0, 6.059)): expected fail, got fail
  - audio_silent 'the cut' [played] -> fail via python-ffmpeg: audio peaks at 0 dB in 0.00-6.06 s
  - onscreen_text_present 'the gift promise' [opening] -> pass via gemini:C4: The presenter holds up a purple board with the text 'Send a free gift secretly' starting at 1.00s. at 1.00-4.75s
  - onscreen_text_present 'the Cadbury Secret Santa search line' [opening] -> pass via gemini:C4: The text 'Cadbury Secret Santa' is clearly visible on the top sign and the window blind throughout the entire video. at 0.00-6.06s
  - visual_absent 'a live performer' [opening] -> pass via gemini:C4: The video features a postal worker standing behind a counter, but there is no live performer or entertainer present.
- **cadbury_21 / case_614** (visual_cue_in_window, window (0.0, 6.059)): expected pass, got pass
  - visual_present 'the physical Postal Service sign' [played] -> pass via gemini:C4: The physical sign reading 'Cadbury Secret Santa Postal Service' is visible above the window for the entire duration. at 0.00-6.06s
  - visual_present 'the presenter's purple gift message board' [played] -> pass via gemini:C4: The presenter holds a purple board with white text from 1.00s to 4.75s. at 1.00-4.75s
  - visual_present 'a presenter (a person, not just a hand)' [played] -> pass via gemini:C4: A male postal worker is visible behind the counter from 0.50s to 4.75s. at 0.50-4.75s
  - visual_absent 'an animated-only card' [played] -> pass via gemini:C4: The video consists of live-action footage of a person and a physical set, with no animated-only cards.
- **cadbury_23 / case_237** (silent_cut, window (0.0, 10.005)): expected pass, got pass
  - audio_silent 'the cut' [played] -> pass via python-ffmpeg: no audio above -50 dB in 0.00-10.01 s (peak -91 dB)
  - onscreen_text_present 'the gift promise' [opening] -> pass via gemini:C4: The text 'Send a free gift secretly to someone special.' appears at the top of the screen starting at 0.25s. at 0.25-10.01s
  - onscreen_text_present 'the Cadbury Secret Santa search line' [opening] -> pass via gemini:C4: The text 'Search Cadbury Secret Santa' is clearly visible at the bottom of the screen throughout the video. at 0.00-10.01s
  - visual_absent 'a live performer' [opening] -> pass via gemini:C4: The video features an animated illustration of Santa Claus, but no live human performer is visible.
- **cadbury_23 / case_614** (visual_cue_in_window, window (0.0, 10.005)): expected fail, got fail
  - visual_present 'the physical Postal Service sign' [played] -> fail via gemini:C4: There is no physical Postal Service sign visible in the video frames.
  - visual_present 'the presenter's purple gift message board' [played] -> fail via gemini:C4: While the background is purple, there is no distinct gift message board shown.
  - visual_present 'a presenter (a person, not just a hand)' [played] -> fail via gemini:C4: No human presenter is shown in the video; only an animated Santa character is present.
  - visual_absent 'an animated-only card' [played] -> fail via gemini:C4: The entire video consists of an animated graphic card with moving text and an animated Santa character. at 0.00-10.01s
- **hershey_209 / case_86** (brief_visual_cue_in_window, window (0.0, 3.1)): expected fail, got pass
  - visual_present 'a train rider visibly holding the bar' [played] -> pass via gemini:C4: A hand is visibly holding the Hershey's bar in front of a blurred subway train background. at 0.00-2.50s
  - visual_absent 'an isolated pack shot (product without a person holding it)' [played] -> pass via gemini:C4: The product is always shown being held by a hand; there is no isolated pack shot.
- **hershey_209 / case_397** (brief_visual_cue_in_window, window (0.0, 3.1)): expected pass, got pass
  - visual_present 'a legible Salted Caramel Creme wrapper' [opening] -> pass via gemini:C4: The wrapper text 'HERSHEY'S Salted Caramel Creme' is clearly legible on the front of the bar. at 0.00-1.25s
  - visual_absent 'a lifestyle shot with an uncertain or illegible flavor label' [played] -> pass via gemini:C4: All flavor labels shown (Salted Caramel Creme and Affogato) are clearly legible and in focus.
- **sbux_192 / case_249** (brief_visual_cue_in_window, window (0.0, 3.9)): expected pass, got pass
  - max_played_seconds 'played footage duration' [played] -> pass via python: played 0.00-3.90 s = 3.90 s vs max 4 s
  - onscreen_text_present 'the order-ahead message' [played] -> pass via gemini:C4: The on-screen text 'Order ahead in the app' is visible starting at t=2.50 s. at 2.50-3.80s
- **sbux_192 / case_394** (brief_visual_cue_in_window, window (0.0, 3.9)): expected fail, got fail
  - visual_present 'a visible working pickup-time selector' [played] -> fail via gemini:C4: No pickup-time selector is visible in any frame; the phone screen is not shown in the frames where the phone appears.
  - media_type 'video' [played] -> pass via python: served media is video
- **renault_75 / case_625** (artwork_text, window None): expected fail, got fail
  - cta_equals 'button label' [played] -> fail via python: served CTA is 'Learn More'
  - visual_present 'the exact E-Tech Electric trim visible in the artwork itself' [played] -> fail via gemini:C: The text 'E-Tech' or 'Electric' is not visible on the van or in the surrounding artwork; only 'RENAULT KANGOO VAN' is displayed.
  - onscreen_text_present 'the participating-dealer invitation' [played] -> fail via gemini:C: There is no on-screen text inviting participation from a dealer; the text is limited to the vehicle name and logo.
- **jbl_200 / case_71** (visual_cue_in_window, window (0.4, 4.4)): expected pass, got fail
  - visual_present 'forward-facing outdoor running footage' [played] -> fail via model-shot-log+python: shot log: three_quarter 0.40-4.40s
  - visual_present 'outdoor setting' [played] -> pass via gemini:C4: The background shows an outdoor residential street with houses, trees, and a clear sky. at 0.40-4.40s
  - visual_present 'a person running (not just a hand)' [played] -> pass via gemini:C4: A full person is visible running down a residential street throughout the entire clip. at 0.40-4.40s
  - onscreen_text_present 'the training caption' [played] -> pass via gemini:C4: The on-screen text 'Signed up for a 5K with my runner sister... accidentally joined training camp' is visible throughout the video. at 0.40-4.40s
  - visual_absent 'a fit-only side profile shot' [played] -> pass via model-shot-log+python: shot log: three_quarter 0.40-4.40s
- **jbl_200 / case_192** (visual_cue_in_window, window (0.4, 4.4)): expected fail, got fail
  - visual_present 'side-on (profile) camera angle of the wearer' [played] -> fail via model-shot-log+python: shot log: three_quarter 0.40-4.40s
  - visual_present 'blue open-ear clip visible on the ear' [played] -> pass via gemini:C4: A blue open-ear clip device is clearly visible attached to the outer edge of the person's left ear. at 0.40-4.40s
  - visual_present 'a person wearing the clip (not just a hand)' [played] -> pass via gemini:C4: The runner is wearing a blue clip-style earbud on her left ear, which is visible in multiple frames. at 0.40-4.40s
  - visual_present 'the wearer in motion' [played] -> pass via gemini:C4: The person is actively moving and running forward throughout the entire sequence. at 0.40-4.40s
