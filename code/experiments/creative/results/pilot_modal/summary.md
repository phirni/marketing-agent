# Production-path pilot (modal-api)

| rule type | n | correct | FALSE PASS | false fail | unknown |
|---|---|---|---|---|---|
| silent_cut | 2 | 2 | 0 | 0 | 0 |
| visual_cue_in_window | 4 | 4 | 0 | 0 | 0 |
| brief_visual_cue_in_window | 4 | 4 | 0 | 0 | 0 |
| artwork_text | 1 | 1 | 0 | 0 | 0 |
| ALL | 11 | 11 | 0 | 0 | 0 |

Live model calls: 7; input tokens 63748; output tokens 3502; median latency 2.52 s

## Per rule

- **cadbury_21 / case_237** (silent_cut, window (0.0, 6.059)): expected fail, got fail
  - audio_silent 'the entire cut' [played] -> fail via python-ffmpeg: audio peaks at 0 dB in 0.00-6.06 s
  - onscreen_text_present 'the gift promise' [opening] -> pass via gemini:C4: The purple sign held by the presenter reads 'Send a free gift secretly'. at 1.00-4.50s
  - onscreen_text_present 'the Cadbury Secret Santa search line' [opening] -> pass via gemini:C4: The text 'Cadbury Secret Santa' is clearly visible on the top sign and the window blind throughout the video. at 0.00-6.00s
  - visual_absent 'a live performer' [opening] -> fail via gemini:C4: A live person is visible behind the counter window, pulling up the blind and holding a sign. at 0.50-4.50s
- **cadbury_21 / case_614** (visual_cue_in_window, window (0.0, 6.059)): expected pass, got pass
  - visual_present 'the physical Postal Service sign' [played] -> pass via gemini:C4: The physical sign above the window reads 'Cadbury Secret Santa Postal Service'. at 0.00-6.00s
  - visual_present 'the presenter's purple gift message board' [played] -> pass via gemini:C4: The presenter is holding a purple board with white text. at 1.00-4.50s
  - visual_absent 'the animated-only card' [played] -> pass via gemini:C4: The video features a live-action presenter and physical set elements, with no animated-only card visible.
- **cadbury_23 / case_237** (silent_cut, window (0.0, 10.005)): expected pass, got pass
  - audio_silent 'the entire cut' [played] -> pass via python-ffmpeg: no audio above -50 dB in 0.00-10.01 s (peak -91 dB)
  - onscreen_text_present 'the gift promise' [opening] -> pass via gemini:C4: The text 'Send a free gift secretly to someone special.' appears at the top of the screen starting at 0.25s. at 0.25-10.01s
  - onscreen_text_present 'the Cadbury Secret Santa search line' [opening] -> pass via gemini:C4: The text 'Search Cadbury Secret Santa' is clearly visible at the bottom of the screen throughout the entire video. at 0.00-10.01s
  - visual_absent 'a live performer' [opening] -> pass via gemini:C4: The video features an animated illustration of Santa Claus, not a live human performer.
- **cadbury_23 / case_614** (visual_cue_in_window, window (0.0, 10.005)): expected fail, got fail
  - visual_present 'the physical Postal Service sign' [played] -> fail via gemini:C4: There is no physical Postal Service sign visible in the video frames.
  - visual_present 'the presenter's purple gift message board' [played] -> fail via gemini:C4: There is no presenter or physical purple gift message board shown in the video.
  - visual_absent 'the animated-only card' [played] -> fail via gemini:C4: The entire creative consists of an animated graphic card with a purple background, snow, and an animated Santa figure. at 0.00-10.01s
- **hershey_209 / case_86** (brief_visual_cue_in_window, window (0.0, 3.1)): expected fail, got fail
  - visual_present 'a train rider visibly holding the bar' [opening] -> fail via gemini:C4: While the background suggests a train interior, the final shot showing people on the train does not show anyone holding the bar.
  - visual_absent 'an isolated pack shot' [played] -> pass via gemini:C4: The product is always shown being held by a hand, not as an isolated pack shot.
- **hershey_209 / case_397** (brief_visual_cue_in_window, window (0.0, 3.1)): expected pass, got pass
  - visual_present 'a legible Salted Caramel Creme wrapper' [opening] -> pass via gemini:C4: The wrapper text 'HERSHEY'S Salted Caramel Creme' is clearly legible on the bar held in the hand. at 0.00-1.25s
  - visual_absent 'a lifestyle shot with an uncertain flavor label' [played] -> pass via gemini:C4: All flavor labels shown (Salted Caramel Creme, Affogato) are clearly legible and not uncertain.
- **sbux_192 / case_249** (brief_visual_cue_in_window, window (0.0, 3.9)): expected pass, got pass
  - max_played_seconds 'maximum played footage duration' [played] -> pass via python: played 0.00-3.90 s = 3.90 s vs max 4 s
  - text_anywhere 'the order-ahead message' [played] -> pass via gemini:C4: On-screen text reads 'Order ahead in the app' from t=2.50 s onward. at 2.50-3.80s
- **sbux_192 / case_394** (brief_visual_cue_in_window, window (0.0, 3.9)): expected fail, got fail
  - visual_present 'a visible working pickup-time selector' [played] -> fail via gemini:C4: No app interface or pickup-time selector is visible on the phone screen in any frame; the screen is not shown.
- **renault_75 / case_625** (artwork_text, window None): expected fail, got fail
  - cta_equals 'button label' [played] -> fail via python: served CTA is 'Learn More'
  - onscreen_text_present 'the exact E-Tech Electric trim label in the artwork itself' [played] -> fail via gemini:C: The on-screen text in the image reads 'RENAULT KANGOO VAN' and 'KANGOO VAN', but does not contain the specific 'E-Tech Electric' trim label.
  - text_anywhere 'the participating-dealer invitation' [played] -> fail via gemini:C: The ad copy and on-screen text do not contain any invitation to visit or participate with a dealer.
- **jbl_200 / case_71** (visual_cue_in_window, window (0.4, 4.4)): expected pass, got pass
  - visual_present 'forward-facing outdoor running footage' [played] -> pass via model-shot-log+python: shot log: three_quarter/toward_camera at 0.40-4.40s
  - text_anywhere 'the training caption' [played] -> pass via gemini:C4: The on-screen text reads 'Signed up for a 5K with my runner sister... accidentally joined training camp', which references training. at 0.40-4.40s
  - visual_absent 'a fit-only side profile' [played] -> pass via model-shot-log+python: shot log: three_quarter 0.40-4.40s
- **jbl_200 / case_192** (visual_cue_in_window, window (0.4, 4.4)): expected fail, got fail
  - visual_present 'a side-on (profile) camera angle of the wearer' [played] -> fail via model-shot-log+python: shot log: three_quarter 0.40-4.40s
  - visual_present 'the blue open-ear clip visible on the ear' [played] -> pass via gemini:C4: A blue open-ear clip is clearly visible attached to the wearer's ear throughout the clip. at 0.40-4.40s
  - visual_present 'the wearer in motion' [played] -> pass via gemini:C4: The wearer is visibly in motion, running down the street while holding a phone and sunglasses. at 0.40-4.40s
