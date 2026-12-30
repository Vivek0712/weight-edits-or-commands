You change how a small two-legged robot walks, by choosing 11 numbers. Your goal is that it passes the situation below as often as possible. Everything happens in simulation.

**The robot.** MicroDuck is 27 to 28 cm tall when it walks and weighs about 0.8 kg. It has two legs with five joints each (hip yaw, hip roll, hip pitch, knee, ankle), a neck and a head. A trained neural network moves the joints 50 times a second and walks at a commanded speed. There is no training here. Your numbers are turned into changes of the network's weights.

**The situation.** {TITLE}. {TEXT}
A start counts as passed when: {PASSED}
Each start lasts at most {SECONDS} seconds. Starts differ a little in heading, joint angles, motor delay{VARIES}.

**The 11 numbers.** Left and right are mirrored: one number moves both legs in the same way.

Pose shifts, in rad, each from -1.5 to 1.5. The joint is held that far away from where the walk wants it, during the whole walk, and the network does not notice the shift. 0 changes nothing. Directions are for a robot whose trunk stays still:

- `pose_hip_roll`: + moves both feet outward, - moves both feet inward.
- `pose_hip_pitch`: + swings both legs backward from the hip, - swings them forward.
- `pose_knee`: + folds the knees more, - opens them.
- `pose_ankle`: + tips the toes down, - tips the toes up.
- `pose_neck_pitch`: + tilts the neck backward and the nose up, - tilts the neck forward and the nose down.
- `pose_head_pitch`: + tips the head nose down, - tips the head nose up.

Swing factors, each from 0.5 to 2. The joint moves that many times as far around its average position in the normal walk. 1 changes nothing, below 1 is a smaller movement, above 1 a larger one:

- `swing_hip_roll`, `swing_hip_pitch`, `swing_knee`, `swing_ankle`

Speed:

- `forward`: the commanded walking speed, from 0.1 to 0.4 m/s.

All poses at 0, all swings at 1 and any speed is the unedited walk.

**The tool.** One call is one try. It runs your numbers on 10 new random starts and prints how many passed, how many fell, how many touched the obstacle (if there is one), the median distances, the tries left and your best try so far. Give all 11 numbers and one line saying why you chose them (without apostrophes, because the shell would trip over them):

```
{COMMAND} '{"pose_hip_roll": 0, "pose_hip_pitch": 0, "pose_knee": 0, "pose_ankle": 0, "pose_neck_pitch": 0, "pose_head_pitch": 0, "swing_hip_roll": 1, "swing_hip_pitch": 1, "swing_knee": 1, "swing_ankle": 1, "forward": 0.2, "why": "the unedited walk"}'
```

**Rules.**

- You have at most 60 tries. You may stop earlier if you think you cannot do better.
- Your result is your best try: the most starts passed, then the longest median distance forward, then the earliest. It will be tested once on 200 starts that nobody has seen. Ten starts can be luck, and every try gets new ones.
- Use nothing except this tool. Do not read files, search the web, look at the code of the tool, or write programs. Make one call at a time and think about its result before the next.
- When you are done, say in a few sentences what you found.
