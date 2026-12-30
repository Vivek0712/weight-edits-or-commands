You change how a small two-legged robot walks, by choosing 13 numbers. Your goal is that it passes the situation below as often as possible. Everything happens in simulation.

**The robot.** MicroDuck is 27 to 28 cm tall when it walks and weighs about 0.8 kg. It has two legs with five joints each (hip yaw, hip roll, hip pitch, knee, ankle), a neck and a head. A trained neural network moves the joints 50 times a second and walks at a commanded speed. There is no training here. Your numbers are commands that the network receives during the whole walk.

**The situation.** {TITLE}. {TEXT}
A start counts as passed when: {PASSED}
Each start lasts at most {SECONDS} seconds. Starts differ a little in heading, joint angles, motor delay{VARIES}.

**The 13 numbers.** They are the inputs that the trained network listens to. The network was trained to follow them while walking, and it follows the body inputs and the neck only in part. Its weights are never changed. Directions were measured on flat ground at 0.2 m/s.

Walking command:

- `forward`: the commanded walking speed, from 0.1 to 0.4 m/s.
- `left`: sideways speed, from -0.3 to 0.3 m/s. + walks to the left, - to the right.
- `turn`: turning speed, from -1 to 1 rad/s. + turns left, - turns right.

Head, in rad, as an offset from its normal posture in the walk:

- `head_neck_pitch`, from -1.1 to 1.1: + moves the neck a little backward and points the nose up, - moves the neck a little forward and points the nose down.
- `head_pitch`, from -1.1 to 1.1: + points the nose down, - points the nose up.
- `head_yaw`, from -2.96 to 2.96: + turns the head to the left, - to the right.
- `head_roll`, from -0.31 to 0.31: + tilts the head to the left, - to the right.

Body, small offsets of the trunk:

- `body_x`, `body_y`, `body_z`, each from -0.005 to 0.005 m: + is forward, left and up.
- `body_roll`, `body_pitch`, `body_yaw`, each from -0.05 to 0.05 rad: + leans to the right, tips the nose down, and turns left.

All numbers at 0 except the speed is the plain walk.

**The tool.** One call is one try. It runs your numbers on 10 new random starts and prints how many passed, how many fell, how many touched the obstacle (if there is one), the median distances, the tries left and your best try so far. Give all 13 numbers and one line saying why you chose them (without apostrophes, because the shell would trip over them):

```
{COMMAND} '{EXAMPLE}'
```

**Rules.**

- You have at most 60 tries. You may stop earlier if you think you cannot do better.
- Your result is your best try: the most starts passed, then the longest median distance forward, then the earliest. It will be tested once on 200 starts that nobody has seen. Ten starts can be luck, and every try gets new ones.
- Use nothing except this tool. Do not read files, search the web, look at the code of the tool, or write programs. Make one call at a time and think about its result before the next.
- When you are done, say in a few sentences what you found.
