# Edit the weights or send a command?

Code, analysis plans, LLM session logs, stored results and paper source for a study by Vivek Raja P S. Everything here is simulated.

A small walking robot, MicroDuck, meets three situations its walking policy was not trained for: a bar at 19 cm, a sill of 20 mm and a sideways shove of 0.6 N s. We change the policy in two ways: by editing the weights of its first and last layers with 11 numbers, or by only setting the 13 commands it already accepts. A large language model (LLM) or an automatic search chooses the numbers. Every run may use at most 60 tries of 10 simulated starts.

**Paper:** [paper/main.pdf](paper/main.pdf). **Earlier experiments:** [open the demonstration](https://vivek0712.github.io/microduck-move-lab/) ([code](https://github.com/Vivek0712/microduck-move-lab)).

## Main results

Mean pass rate of the returned policies on 200 unseen starts, in percent. 5 runs for each LLM method, 20 for each search.

| Method | Bar | Sill | Shove |
|---|---|---|---|
| LLM, weight edits | 89.8 | 78.7 | 86.6 |
| Random search, weight edits | 27.1 | 22.4 | 18.5 |
| CMA-ES, weight edits | 40.5 | 67.0 | 55.9 |
| CMA-ES, weight edits without compensation | 10.5 | 72.6 | 63.5 |
| Random search, commands | 0.0 | 28.6 | 87.0 |
| LLM, commands | 0.0 | 40.4 | 97.8 |

Differences in points, with 95% bootstrap intervals over runs. The plan asked for an interval above 0 in at least two of three situations.

| Statement | Bar | Sill | Shove | Outcome |
|---|---|---|---|---|
| LLM edits minus the better of random search and CMA-ES | +49.3 [35.0, 61.9] | +11.7 [1.9, 22.0] | +30.7 [20.4, 41.4] | shown |
| LLM edits minus LLM commands | +89.8 [85.6, 93.2] | +38.3 [26.9, 49.1] | -11.2 [-16.3, -6.5] | shown |
| LLM edits minus command search | +89.8 [85.7, 93.2] | +50.1 [43.0, 56.8] | -0.4 [-7.6, 7.2] | shown |
| LLM commands minus command search | 0.0 [0.0, 0.0] | +11.8 [0.2, 23.7] | +10.8 [5.2, 17.3] | shown |

**Read these with care.**

- Every pass of the LLM edits under the bar touched the floor with something other than the feet. If only the feet may touch, the score is 0.
- At the sill, CMA-ES without compensation came close to the LLM edits: +6.1 points [-0.5, 12.5] (post hoc).
- Under the shove, commands mostly turn the robot away. Only 1.8% of starts with LLM commands both passed and ended within 30 cm of the line, against 82.5% with LLM edits. No method was told to hold the line.
- The last statement rests on weak evidence at the sill.
- One robot, one policy, one LLM, five sessions per cell. The LLM reads a description of the robot that the searches do not get.

## The first obstacles had a fault

The first bar and sill were 80 cm wide, and a policy could pass by walking around them. Several LLM sessions noticed this and said so. We made both obstacles 10 m wide and ran every method on them again from the start, under a third plan written after the first results. The shove has no obstacle and was not run again.

**For the bar and the sill use `results-spanning/`. For the shove use `results/`.** The bar and sill numbers in `results/` come from the faulty tasks and are kept for completeness.

## Layout

| Path | Content |
|---|---|
| `RULE.md` | first analysis plan |
| `RULE-2.md` | second plan: the LLM with commands only |
| `RULE-3.md` | third plan: the repaired bar and sill, and the four statements above |
| `DEVIATIONS.md` | note on the second machine for the searches |
| `experiments/` | edit space, tasks, searches, LLM tools and prompts, scoring, analysis |
| `results/` | first and second plan: every try, every scored start, LLM session logs |
| `results-spanning/` | third plan, the same; `decisions.json` holds the four statements |
| `paper/` | LaTeX source, and the scripts that write every number and figure from the results |
| `docs/reproduce.md` | versions, commands, and which commit is which |

The plans are word for word and are not edited. They were not deposited in an external registry; the commit history is the only record of their order.

## Names in the files

| Here and in the paper | Files and plans |
|---|---|
| LLM, weight edits | arm `a`, `llm/` |
| random search and CMA-ES, weight edits | arms `b` and `c` |
| random search, commands | arm `d` |
| CMA-ES without compensation | arm `e` |
| LLM, commands | arm `f`, `llm-command/` |
| comparison of methods, ablation, changed physics | `E1`, `E2`, `E3` |
| bar, sill, shove | `low-bar`, `sill`, `shove` |
| fixed edits for bar, sill, shove | published edits: limbo, high step, wide walk |
| only the feet touch the floor | `strict`, and the stored column `floor` |

## Licenses

- **Code, text and results of this repository:** [MIT](LICENSE), Copyright (c) 2026 Vivek Raja P S, unless stated otherwise below.
- **Pictures that show the robot** (`paper/figures/fig_strip.pdf`, and that figure in `paper/main.pdf`): robot shapes by [Pollen Robotics](https://github.com/pollen-robotics/microduck_rl), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), rendered in simulation. The pictures are under the same license.
- **The walking policy** [microduck-walk](https://huggingface.co/cagataydev/microduck-walk) by Cagatay Cali is not copied here, because its page states no license. The scripts download it from there.

## Thanks

To Sungmin Cho, Jangwon Kim, Jongsoo Lee and Soohee Han for [EDIT](https://arxiv.org/abs/2612.14417), the work this study builds on, to [Pollen Robotics](https://github.com/pollen-robotics/microduck) for the open MicroDuck, to Cagatay Cali for [Quack](https://github.com/cagataycali/quack-the-microduck) and the walking policy, to the authors of the [servo friction models](https://arxiv.org/abs/2410.08650), and to the developers of [MuJoCo](https://mujoco.org). None of them took part in this study or endorsed it.

Claude Opus 5.6 (Anthropic) is the LLM under study. Under the author's direction, the same model also helped to design the experiments, write the code, run the experiments, search the literature and draft the text. The author takes full responsibility for the content.

## How to cite

```bibtex
@misc{raja2026editorcommand,
  title        = {Edit the Weights or Send a Command? Language-Model Edits to a Biped Walking Policy},
  author       = {{Raja P S}, Vivek},
  year         = {2026},
  howpublished = {\url{https://github.com/Vivek0712/weight-edits-or-commands}}
}
```
