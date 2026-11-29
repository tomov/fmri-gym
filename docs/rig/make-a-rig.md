# Making a rig file

The rig form, `uv run nigym rig`, goes through a [rig file](rig-file.md) in six steps. It checks each field as you fill it in. It saves only a file that a run would accept. At the end you have a rig file in `configs/<team>/rigs/`, ready to commit and to measure.

The form is a window of the `gui` extra. Name this extra in your `uv sync` line, with every other extra you use ([Installation](../setup/install.md)).

## Open the form

Run the form on the computer that the rig describes. Plug in its screen, input devices and trigger line as they are during a recording. Several steps of the form look for them.

```bash
uv run nigym rig
```

Pick a rig in the list, which holds every team's rigs and the examples, and press **Open**. For a new rig, press **New rig...** and give the team and the rig's name. The team is the folder that holds its rigs, by convention the PI's initials. Name the rig after its place and its equipment. Write both in letters, digits, `_` and `-`. The new file, `configs/<team>/rigs/<rig>.json`, is written when you save it.

To open one rig file directly, a new one when the file does not exist:

```bash
uv run nigym rig --rig configs/<team>/rigs/<rig>.json
```

The command's other options measure the rig ([Measuring the rig](measure-the-rig.md)); all of them are in [Commands](../reference/cli.md#nigym-rig).

## Go through the six steps

Each step must be complete before **Next**, and says in red what it still needs. Only the options that apply to your choices so far are shown.

1. **About this rig.** Fill in the rig's notes: the PI's initials, the modality, the monitor or projector and the photodiode. Add the sound path to the ear, the trigger hardware, and anything else under notes. Say what is actually plugged in, and write "none" for a part the rig does not have.
2. **Screen, sound, fixation and data.** Pick the participant's screen: monitors are numbered, so recognise it by its resolution and refresh rate. Choose fullscreen, or a window and its size. Leave vsync on, unless the display test says that this computer cannot lock to the refresh ([Timing](../data/timing.md)). Measure the width and height of the image that the participant sees. Measure the distance from their eye to it, through the mirror in a scanner. **Measure on the screen...** shows a square on the participant's screen. Resize it with the arrow keys until a ruler shows 10 cm each way. Hold Shift for bigger steps. Press Enter, and the form fills in the width and height. The form keeps the diagonal and the aspect ratio consistent with them. It says what the image spans in degrees. It warns when the image's shape is not the shape of the screen's pixels. Then choose whether the games' sound plays. Choose the data folder. Choose the seconds of fixation at the start and at the end of every run. A new rig starts with 10 s each. The box at the bottom holds settings that only other experiment programs read.

    ![Step 2 of the form, filled for the MEG example rig.](../images/screens/rig-form-step-2.png)

3. **Response devices.** Tick the participant's input devices; the keyboard is always ticked. With a controller plugged in, the step says what it is read as. It also says when the controller was last calibrated on this computer. **Calibrate controller...** opens `nigym gamepad` on it ([Controllers and calibration](controllers.md)). **Look again** looks for a controller again. For a button box that types keys by itself, add its buttons one at a time. Press **Press a button...**, then press the button on the box. Say what it stands for.
4. **Triggers.** Pick the preset that matches your rig, and press **Apply**. Then adjust how a run starts, the trigger line, its port and the codes ([Triggers and sync](triggers.md)). The port list holds the ports found on this computer. With a trigger line, press **Test: send the run start code**. It opens the line as a run would, and sends one code. Check that the recording shows it.

    ![Step 4 of the form: the run starts by sending a code, and codes go out on a serial port.](../images/screens/rig-form-step-4.png)

5. **Rig measurement equipment.** Set how the photodiode is read, and its sound-card input ([Measuring the rig](measure-the-rig.md#the-measurement-equipment)). Say whether a microphone is at the ear. Set the recording's sampling rate, and more frame rates to test. Set the corner and the size of the square under the photodiode. Set the address of the eye tracker's Host PC. The step lists what a rig measurement will test on this rig.
6. **Save and check.** Read the summary of what every run on this rig gets, and press **Save**. Once the file is saved as shown, the step's buttons run the short and the long rig measurement.

    ![Step 6 of the form: the summary of every run on the rig, what a rig measurement will test, and Save.](../images/screens/rig-form-step-6.png)

**Close** asks before it drops changes that are not saved.

## Commit the rig file

Share the rig file through the repository. Then every computer that plays the rig reads the same file, and each change is reviewed. Commit it on a branch, and open a pull request:

```bash
git switch -c rig-<rig>
git add configs/<team>/rigs/<rig>.json
git commit -m "Add the rig <rig> of <team>"
```

Change a rig the same way. Open it in the form, change it, save it, and open a pull request. The `measured/` folder beside it stays out of git ([Where rig files live](rig-file.md#where-rig-files-live)).

## Make a mock rig from the laptop example

A mock rig is for any computer. Use it to try sessions, to develop and to train experimenters ([The mock rig and the acquisition rig](rig-file.md#the-mock-rig-and-the-acquisition-rig)). Start one from the laptop example, a window and the keyboard with no scanner:

```bash
mkdir -p configs/<team>/rigs
cp configs/examples/rigs/laptop.json configs/<team>/rigs/<rig>.json
uv run nigym rig --rig configs/<team>/rigs/<rig>.json
```

In the form, replace the example's notes with your own, measure the screen you use, and save. For a mock rig with a controller, copy `xbox.json` or `gmpd3.json` instead.

## When it fails

- **`this window needs PySide6`**: the `gui` extra is not installed. Run `uv sync` with `--extra gui` and every other extra you use. On Linux, the window also needs `libxcb-cursor0` and a display ([Installation](../setup/install.md)).
- **Save stays off**: a step is not complete. After "To save:", the last step says what is missing. Go back to the step it names. Save is also off when the file on disk already says what the form shows. The step then says where the file is saved.
- **A run refuses the rig file**: open the file in the form. The form starts from the file as written, and says what each step needs. Each message, and what to do about it, is in [Troubleshooting](../troubleshooting.md).
