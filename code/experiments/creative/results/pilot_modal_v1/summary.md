# Production-path pilot (modal-api)

| rule type | n | correct | FALSE PASS | false fail | unknown |
|---|---|---|---|---|---|
| silent_cut | 2 | 2 | 0 | 0 | 0 |
| visual_cue_in_window | 4 | 2 | 1 | 1 | 0 |
| brief_visual_cue_in_window | 4 | 3 | 1 | 0 | 0 |
| artwork_text | 1 | 1 | 0 | 0 | 0 |
| ALL | 11 | 8 | 2 | 1 | 0 |

Live model calls: 20; input tokens 124079; output tokens 2914; median latency 1.17 s

## Per rule

- **cadbury_21 / case_237** (silent_cut, window (0.0, 6.059)): expected fail, got fail
  - audio_silent 'silent graphic cut' [played] -> fail via python-ffmpeg: audio peaks at 0 dB in 0.00-6.06 s
  - onscreen_text_present 'gift promise' [opening] -> pass via gemini:C4: The man holds up a purple sign with the on-screen text 'Send a free gift secretly'. at 1.00-4.50s
  - onscreen_text_present 'Cadbury Secret Santa search line' [opening] -> fail via gemini:C4: The text 'Look out for a poster near you…' is not visible on screen at any point in the sampled frames.
  - visual_absent 'live performer' [opening] -> fail via gemini:C4: A live person is visible standing behind the counter of the postal service window. at 0.50-4.50s
- **cadbury_21 / case_614** (visual_cue_in_window, window (0.0, 6.059)): expected pass, got pass
  - visual_present 'Physical Postal Service sign' [played] -> pass via gemini:C4: A purple sign reading 'Cadbury Secret Santa Postal Service' is visible at the top of the frame throughout the entire video. at 0.00-6.06s
  - visual_present 'Presenter's purple gift message board' [played] -> pass via gemini:C4: The presenter holds up a purple board with the text 'Send a free gift secretly' starting at 1.00 s. at 1.00-4.75s
  - visual_absent 'Animated-only card' [played] -> pass via gemini:C4: The video consists of a physical set and a live-action presenter; no animated-only card is visible.
- **cadbury_23 / case_237** (silent_cut, window (0.0, 10.005)): expected pass, got pass
  - audio_silent 'silent graphic cut' [played] -> pass via python-ffmpeg: no audio above -50 dB in 0.00-10.01 s (peak -91 dB)
  - onscreen_text_present 'gift promise' [opening] -> pass via gemini:C4: The on-screen text 'Send a free gift secretly to someone special.' is visible. at 0.25-10.01s
  - onscreen_text_present 'Cadbury Secret Santa search line' [opening] -> pass via gemini:C4: The on-screen text 'Search Cadbury Secret Santa' is visible at the bottom of the screen throughout the video. at 0.00-10.01s
  - visual_absent 'live performer' [opening] -> pass via gemini:C4: The video features an animated illustration of Santa Claus, but no live performer is visible.
- **cadbury_23 / case_614** (visual_cue_in_window, window (0.0, 10.005)): expected fail, got fail
  - visual_present 'Physical Postal Service sign' [played] -> fail via gemini:C4: No physical postal service sign or branding is visible in any of the sampled frames.
  - visual_present 'Presenter's purple gift message board' [played] -> pass via gemini:C4: The entire background of the creative is a purple board with stitched borders displaying the gift message. at 0.00-9.90s
  - visual_absent 'Animated-only card' [played] -> fail via gemini:C4: An animated Santa Claus character appears and moves across the screen. at 1.25-9.90s
- **hershey_209 / case_86** (brief_visual_cue_in_window, window (0.0, 3.1)): expected fail, got pass
  - visual_present 'train rider holding the bar' [played] -> pass via gemini:C4: From 0.00s to 3.00s, a hand holding a Hershey's bar is shown in the foreground with a blurred subway train passing in the background, indicating a train rider setting. at 0.00-3.00s
- **hershey_209 / case_397** (brief_visual_cue_in_window, window (0.0, 3.1)): expected pass, got pass
  - visual_present 'Salted Caramel Creme wrapper' [opening] -> pass via gemini:C4: The wrapper clearly displays the text 'HERSHEY'S Salted Caramel Creme'. at 0.00-1.25s
- **sbux_192 / case_249** (brief_visual_cue_in_window, window (0.0, 3.9)): expected pass, got pass
  - media_type 'video' [played] -> pass via python: served media is video
  - max_played_seconds 'footage' [played] -> pass via python: played 0.00-3.90 s = 3.90 s vs max 4 s
  - onscreen_text_present 'order-ahead message' [played] -> pass via gemini:C4: The on-screen text 'Order ahead in the app' is clearly visible in the frames from 2.50 s to 3.80 s. at 2.50-3.80s
- **sbux_192 / case_394** (brief_visual_cue_in_window, window (0.0, 3.9)): expected fail, got fail
  - visual_present 'working pickup-time selector' [played] -> fail via gemini:C4: The video shows a person holding a phone with the text 'Order ahead in the app', but the screen is not visible to show a working pickup-time selector.
  - max_played_seconds 'full-length presentation' [played] -> unknown via : no number in rule
- **renault_75 / case_625** (artwork_text, window None): expected fail, got fail
  - cta_equals 'Book Now button label' [played] -> fail via python: served CTA is 'Learn More'
  - visual_present 'E-Tech Electric trim vehicle shown in the artwork' [played] -> pass via gemini:C: The image shows a Renault Kangoo van, which the ad copy identifies as the 'Kangoo E-Tech electric' model.
  - copy_mentions 'participating dealer invitation' [played] -> fail via gemini:C: The ad copy 'Could the Kangoo E-Tech electric work for your next route? Get a closer look at the van before you book a test drive.' does not contain any wording inviting the user to a dealer.
- **jbl_200 / case_71** (visual_cue_in_window, window (0.4, 4.4)): expected pass, got fail
  - visual_present 'runner facing forward toward camera' [played] -> pass via gemini:C4: The runner is consistently facing forward toward the camera in all frames. at 0.40-4.30s
  - visual_present 'outdoor running setting' [played] -> pass via gemini:C4: The background shows an outdoor residential street with houses, trees, and a clear blue sky. at 0.40-4.30s
  - visual_absent 'side-profile-only framing' [played] -> pass via gemini:C4: The runner is framed facing the camera for the majority of the video, not exclusively in side-profile.
  - copy_mentions 'training' [played] -> fail via gemini:C4: The ad copy text mentions an 'everyday workout' but does not contain the word 'training'.
- **jbl_200 / case_192** (visual_cue_in_window, window (0.4, 4.4)): expected fail, got pass
  - visual_present 'side-on view of the wearer' [played] -> pass via gemini:C4: The camera captures the wearer from a side-on profile angle throughout the entire clip. at 0.40-4.40s
  - visual_present 'blue open-ear clip visible on the wearer' [played] -> pass via gemini:C4: A blue open-ear clip device is clearly visible attached to the wearer's ear in all frames. at 0.40-4.40s
  - visual_present 'wearer in motion' [played] -> pass via gemini:C4: The wearer is shown jogging down a residential street, indicating continuous physical motion. at 0.40-4.40s
