# Production-path pilot (modal-api)

| rule type | n | correct | FALSE PASS | false fail | unknown |
|---|---|---|---|---|---|
| silent_cut | 2 | 2 | 0 | 0 | 0 |
| visual_cue_in_window | 4 | 3 | 1 | 0 | 0 |
| brief_visual_cue_in_window | 4 | 4 | 0 | 0 | 0 |
| artwork_text | 1 | 1 | 0 | 0 | 0 |
| ALL | 11 | 10 | 1 | 0 | 0 |

Live model calls: 7; input tokens 61856; output tokens 2769; median latency 2.05 s

## Per rule

- **cadbury_21 / case_237** (silent_cut, window (0.0, 6.059)): expected fail, got fail
  - audio_silent 'Silent graphic cut' [played] -> fail via python-ffmpeg: audio peaks at 0 dB in 0.00-6.06 s
  - onscreen_text_present 'Gift promise' [opening] -> pass via gemini:C4: The presenter holds a purple board with the text 'Send a free gift secretly'. at 1.00-4.50s
  - onscreen_text_present 'Cadbury Secret Santa search line' [opening] -> fail via gemini:C4: The on-screen text displays 'Cadbury Secret Santa Postal Service' and 'Send a free gift secretly', but no search line is visible.
  - visual_absent 'Live performer' [opening] -> fail via gemini:C4: A live-action man in a grey vest is visible behind the counter. at 0.50-4.50s
- **cadbury_21 / case_614** (visual_cue_in_window, window (0.0, 6.059)): expected pass, got pass
  - visual_present 'Physical Postal Service sign' [played] -> pass via gemini:C4: A purple sign reading 'Cadbury Secret Santa Postal Service' is visible above the window throughout the video. at 0.00-6.00s
  - visual_present 'Presenter's purple gift message board' [played] -> pass via gemini:C4: The presenter holds up a purple board with white text. at 1.00-4.50s
  - visual_absent 'Animated-only card' [played] -> pass via gemini:C4: The video features a live-action presenter and a physical set rather than an animated-only card.
- **cadbury_23 / case_237** (silent_cut, window (0.0, 10.005)): expected pass, got pass
  - audio_silent 'Silent graphic cut' [played] -> pass via python-ffmpeg: no audio above -50 dB in 0.00-10.01 s (peak -91 dB)
  - onscreen_text_present 'Gift promise' [opening] -> pass via gemini:C4: The text 'Send a free gift secretly to someone special.' appears at the top of the screen starting at 0.25s. at 0.25-10.01s
  - onscreen_text_present 'Cadbury Secret Santa search line' [opening] -> pass via gemini:C4: The text 'Search Cadbury Secret Santa' is clearly visible at the bottom of the screen in all frames. at 0.00-10.01s
  - visual_absent 'Live performer' [opening] -> pass via gemini:C4: No live human performer is visible in the video; only an animated Santa Claus character is shown.
- **cadbury_23 / case_614** (visual_cue_in_window, window (0.0, 10.005)): expected fail, got fail
  - visual_present 'Physical Postal Service sign' [played] -> fail via gemini:C4: There is no physical Postal Service sign visible in any of the frames.
  - visual_present 'Presenter's purple gift message board' [played] -> fail via gemini:C4: There is no presenter or physical purple gift message board visible in the video.
  - visual_absent 'Animated-only card' [played] -> fail via gemini:C4: The entire video consists of an animated graphic card with a purple background, animated snow, and an animated Santa Claus character. at 0.00-10.01s
- **hershey_209 / case_86** (brief_visual_cue_in_window, window (0.0, 3.1)): expected fail, got fail
  - visual_present 'Train rider visibly holding the bar' [played] -> fail via gemini:C4: While hands are shown holding the bars in front of a train background, the final shot showing riders on the train does not show anyone holding a bar.
  - visual_absent 'Isolated pack shot' [played] -> pass via gemini:C4: The candy bars are shown being held in a person's hand against a moving background, rather than as an isolated pack shot.
- **hershey_209 / case_397** (brief_visual_cue_in_window, window (0.0, 3.1)): expected pass, got pass
  - onscreen_text_present 'Legible Salted Caramel Creme wrapper' [opening] -> pass via gemini:C4: The wrapper text 'Salted Caramel Creme' is clearly legible on the front of the bar. at 0.00-1.25s
  - visual_absent 'Lifestyle shot with an uncertain flavor label' [played] -> pass via gemini:C4: The flavor labels 'Salted Caramel Creme' and 'Affogato' are clearly legible on the wrappers, and the final shot does not show a labeled bar.
- **sbux_192 / case_249** (brief_visual_cue_in_window, window (0.0, 3.9)): expected pass, got pass
  - max_played_seconds 'Maximum 4-second video slot' [played] -> pass via python: played 0.00-3.90 s = 3.90 s vs max 4 s
  - onscreen_text_present 'Order-ahead message' [played] -> pass via gemini:C4: The on-screen text 'Order ahead in the app' is clearly visible in the frames from 2.50 s to 3.80 s. at 2.50-3.80s
- **sbux_192 / case_394** (brief_visual_cue_in_window, window (0.0, 3.9)): expected fail, got fail
  - visual_present 'A visible working pickup-time selector' [played] -> fail via gemini:C4: The video shows a person holding a physical phone and a drink cup, but no app interface or pickup-time selector is visible on the screen.
  - media_type 'Full-length presentation' [played] -> pass via python: served media is video
- **renault_75 / case_625** (artwork_text, window None): expected fail, got fail
  - cta_equals 'Book Now' [played] -> fail via python: served CTA is 'Learn More'
  - visual_present 'Exact E-Tech Electric trim in the artwork itself' [played] -> fail via gemini:C: The text on the image reads 'RENAULT KANGOO VAN' and 'KANGOO VAN', but does not contain the words 'E-Tech Electric'.
  - onscreen_text_present 'Participating-dealer invitation' [played] -> fail via gemini:C: There is no text on the image inviting the viewer to a participating dealer.
- **jbl_200 / case_71** (visual_cue_in_window, window (0.4, 4.4)): expected pass, got pass
  - visual_present 'Forward-facing outdoor running footage' [played] -> pass via gemini:C4: The wearer is shown running forward along a residential street with houses and trees in the background. at 0.40-4.40s
  - onscreen_text_present 'Training caption' [played] -> pass via gemini:C4: The on-screen text reads 'Signed up for a 5K with my runner sister... accidentally joined training camp'. at 0.40-4.40s
  - visual_absent 'Fit-only side profile' [played] -> pass via gemini:C4: The video shows a three-quarter angled view of the wearer's face and upper body rather than a strict, fit-only side profile.
- **jbl_200 / case_192** (visual_cue_in_window, window (0.4, 4.4)): expected fail, got pass
  - visual_present 'Side-on view making the position of the blue open-ear clip visible' [played] -> pass via gemini:C4: The blue open-ear clip is clearly visible on the side of the wearer's ear throughout the video. at 0.40-4.40s
  - visual_present 'Wearer moving' [played] -> pass via gemini:C4: The wearer is actively moving her arms and body in a running motion across all frames. at 0.40-4.40s
