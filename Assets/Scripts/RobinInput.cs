using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

/// <summary>
/// All the game's input in one place, for one or two players. Works with the new Input System or the old
/// Input Manager, whichever the project has turned on.
///
/// One player:  WASD or arrow keys + Space, or any gamepad.
/// Two players: player 1 (robin) = WASD + Space, player 2 (bear) = arrow keys + Enter / Right Ctrl.
///              With two gamepads each player gets one; with one gamepad it goes to player 2.
/// </summary>
public static class RobinInput
{
    public static bool TwoPlayer;

    // Scripted input, used by the automatic play-test to drive the players like real people would.
    public static bool Scripted;
    public static readonly Vector2[] ScriptMove = new Vector2[2];
    public static readonly bool[] ScriptJumpHeld = new bool[2];
    static readonly bool[] scriptJumpPending = new bool[2];
    public static void ScriptPressJump(int player) { scriptJumpPending[player] = true; ScriptJumpHeld[player] = true; }

#if ENABLE_INPUT_SYSTEM
    static Gamepad PadFor(int player)
    {
        if (!TwoPlayer) return player == 0 ? Gamepad.current : null;
        var pads = Gamepad.all;
        if (pads.Count >= 2) return pads[player];
        if (pads.Count == 1) return player == 1 ? pads[0] : null;
        return null;
    }
#endif

    public static Vector2 Move(int player)
    {
        if (Scripted) return ScriptMove[player];
        Vector2 v = Vector2.zero;
        bool wasd = player == 0;
        bool arrows = !TwoPlayer || player == 1;
#if ENABLE_INPUT_SYSTEM
        var k = Keyboard.current;
        if (k != null)
        {
            if ((wasd && k.wKey.isPressed) || (arrows && k.upArrowKey.isPressed)) v.y += 1f;
            if ((wasd && k.sKey.isPressed) || (arrows && k.downArrowKey.isPressed)) v.y -= 1f;
            if ((wasd && k.dKey.isPressed) || (arrows && k.rightArrowKey.isPressed)) v.x += 1f;
            if ((wasd && k.aKey.isPressed) || (arrows && k.leftArrowKey.isPressed)) v.x -= 1f;
        }
        var g = PadFor(player);
        if (g != null)
        {
            Vector2 s = g.leftStick.ReadValue();
            if (s.sqrMagnitude > 0.02f) v += s;
        }
#elif ENABLE_LEGACY_INPUT_MANAGER
        if ((wasd && Input.GetKey(KeyCode.W)) || (arrows && Input.GetKey(KeyCode.UpArrow))) v.y += 1f;
        if ((wasd && Input.GetKey(KeyCode.S)) || (arrows && Input.GetKey(KeyCode.DownArrow))) v.y -= 1f;
        if ((wasd && Input.GetKey(KeyCode.D)) || (arrows && Input.GetKey(KeyCode.RightArrow))) v.x += 1f;
        if ((wasd && Input.GetKey(KeyCode.A)) || (arrows && Input.GetKey(KeyCode.LeftArrow))) v.x -= 1f;
#endif
        return Vector2.ClampMagnitude(v, 1f);
    }

    public static bool JumpPressed(int player)
    {
        if (Scripted)
        {
            bool p = scriptJumpPending[player];
            scriptJumpPending[player] = false;
            return p;
        }
#if ENABLE_INPUT_SYSTEM
        var k = Keyboard.current;
        var g = PadFor(player);
        bool key = false;
        if (k != null)
        {
            if (player == 0) key = k.spaceKey.wasPressedThisFrame;
            else key = k.enterKey.wasPressedThisFrame || k.numpadEnterKey.wasPressedThisFrame || k.rightCtrlKey.wasPressedThisFrame;
        }
        return key || (g != null && g.buttonSouth.wasPressedThisFrame);
#elif ENABLE_LEGACY_INPUT_MANAGER
        if (player == 0) return Input.GetKeyDown(KeyCode.Space);
        return Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.KeypadEnter) || Input.GetKeyDown(KeyCode.RightControl);
#else
        return false;
#endif
    }

    public static bool JumpHeld(int player)
    {
        if (Scripted) return ScriptJumpHeld[player];
#if ENABLE_INPUT_SYSTEM
        var k = Keyboard.current;
        var g = PadFor(player);
        bool key = false;
        if (k != null)
        {
            if (player == 0) key = k.spaceKey.isPressed;
            else key = k.enterKey.isPressed || k.numpadEnterKey.isPressed || k.rightCtrlKey.isPressed;
        }
        return key || (g != null && g.buttonSouth.isPressed);
#elif ENABLE_LEGACY_INPUT_MANAGER
        if (player == 0) return Input.GetKey(KeyCode.Space);
        return Input.GetKey(KeyCode.Return) || Input.GetKey(KeyCode.KeypadEnter) || Input.GetKey(KeyCode.RightControl);
#else
        return false;
#endif
    }

    /// <summary>Player 1: R goes back to the nest. Player 2: Right Shift pops the bear back beside the robin.</summary>
    public static bool ResetPressed(int player)
    {
        if (Scripted) return false;
#if ENABLE_INPUT_SYSTEM
        var k = Keyboard.current;
        var g = PadFor(player);
        bool key = k != null && (player == 0 ? k.rKey.wasPressedThisFrame : k.rightShiftKey.wasPressedThisFrame);
        return key || (g != null && g.selectButton.wasPressedThisFrame);
#elif ENABLE_LEGACY_INPUT_MANAGER
        return Input.GetKeyDown(player == 0 ? KeyCode.R : KeyCode.RightShift);
#else
        return false;
#endif
    }

    /// <summary>1 or 2 on the start menu (number keys, or a gamepad's A / B), otherwise 0.</summary>
    public static int MenuChoice
    {
        get
        {
            if (Scripted) return 0;
#if ENABLE_INPUT_SYSTEM
            var k = Keyboard.current;
            if (k != null)
            {
                if (k.digit1Key.wasPressedThisFrame || k.numpad1Key.wasPressedThisFrame) return 1;
                if (k.digit2Key.wasPressedThisFrame || k.numpad2Key.wasPressedThisFrame) return 2;
            }
            var g = Gamepad.current;
            if (g != null)
            {
                if (g.buttonSouth.wasPressedThisFrame) return 1;
                if (g.buttonEast.wasPressedThisFrame) return 2;
            }
#elif ENABLE_LEGACY_INPUT_MANAGER
            if (Input.GetKeyDown(KeyCode.Alpha1) || Input.GetKeyDown(KeyCode.Keypad1)) return 1;
            if (Input.GetKeyDown(KeyCode.Alpha2) || Input.GetKeyDown(KeyCode.Keypad2)) return 2;
#endif
            return 0;
        }
    }

    /// <summary>M (or a gamepad's Start): back to the hub, or from the hub to the title screen.</summary>
    public static bool MenuPressed
    {
        get
        {
            if (Scripted) return false;
#if ENABLE_INPUT_SYSTEM
            var k = Keyboard.current;
            var g = Gamepad.current;
            return k != null && k.mKey.wasPressedThisFrame;
#elif ENABLE_LEGACY_INPUT_MANAGER
            return Input.GetKeyDown(KeyCode.M);
#else
            return false;
#endif
        }
    }

    /// <summary>P (or a gamepad's Start): open or close the pause menu. Esc does too, once the mouse is free.</summary>
    public static bool PausePressed
    {
        get
        {
            if (Scripted) return false;
#if ENABLE_INPUT_SYSTEM
            var k = Keyboard.current;
            bool pad = false;
            foreach (var g in Gamepad.all) pad |= g.startButton.wasPressedThisFrame;
            return (k != null && k.pKey.wasPressedThisFrame) || pad;
#elif ENABLE_LEGACY_INPUT_MANAGER
            return Input.GetKeyDown(KeyCode.P);
#else
            return false;
#endif
        }
    }

    /// <summary>Space, Enter or a gamepad's A: choose the highlighted menu item.</summary>
    public static bool ConfirmPressed
    {
        get
        {
            if (Scripted) return false;
#if ENABLE_INPUT_SYSTEM
            var k = Keyboard.current;
            bool pad = false;
            foreach (var g in Gamepad.all) pad |= g.buttonSouth.wasPressedThisFrame;
            return (k != null && (k.spaceKey.wasPressedThisFrame || k.enterKey.wasPressedThisFrame || k.numpadEnterKey.wasPressedThisFrame)) || pad;
#elif ENABLE_LEGACY_INPUT_MANAGER
            return Input.GetKeyDown(KeyCode.Space) || Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.KeypadEnter);
#else
            return false;
#endif
        }
    }

    /// <summary>C (or a gamepad's top button) on the title screen: carry on from the saved game.</summary>
    public static bool ContinuePressed => WardrobePressed;

    /// <summary>L on the title screen: switch between the New and Classic looks.</summary>
    public static bool LookPressed
    {
        get
        {
            if (Scripted) return false;
#if ENABLE_INPUT_SYSTEM
            var k = Keyboard.current;
            return k != null && k.lKey.wasPressedThisFrame;
#elif ENABLE_LEGACY_INPUT_MANAGER
            return Input.GetKeyDown(KeyCode.L);
#else
            return false;
#endif
        }
    }

    /// <summary>N, anywhere: mute or unmute the music.</summary>
    public static bool MusicPressed
    {
        get
        {
            if (Scripted) return false;
#if ENABLE_INPUT_SYSTEM
            var k = Keyboard.current;
            return k != null && k.nKey.wasPressedThisFrame;
#elif ENABLE_LEGACY_INPUT_MANAGER
            return Input.GetKeyDown(KeyCode.N);
#else
            return false;
#endif
        }
    }

    /// <summary>C (or a gamepad's top button): open the wardrobe in the hub.</summary>
    public static bool WardrobePressed
    {
        get
        {
            if (Scripted) return false;
#if ENABLE_INPUT_SYSTEM
            var k = Keyboard.current;
            var g = Gamepad.current;
            return (k != null && k.cKey.wasPressedThisFrame) || (g != null && g.buttonNorth.wasPressedThisFrame);
#elif ENABLE_LEGACY_INPUT_MANAGER
            return Input.GetKeyDown(KeyCode.C);
#else
            return false;
#endif
        }
    }

    /// <summary>
    /// A single menu step from arrows, WASD, or any gamepad's d-pad or left stick: +1 (up / right), -1 (down / left)
    /// or 0. Holding a direction repeats the step after a short pause, so long lists are quick to get through.
    /// </summary>
    public static int MenuStep(bool vertical)
    {
        if (Scripted) return 0;
#if ENABLE_INPUT_SYSTEM
        var k = Keyboard.current;
        int step = 0;
        if (k != null)
        {
            if (vertical)
            {
                if (k.upArrowKey.wasPressedThisFrame || k.wKey.wasPressedThisFrame) step++;
                if (k.downArrowKey.wasPressedThisFrame || k.sKey.wasPressedThisFrame) step--;
            }
            else
            {
                if (k.rightArrowKey.wasPressedThisFrame || k.dKey.wasPressedThisFrame) step++;
                if (k.leftArrowKey.wasPressedThisFrame || k.aKey.wasPressedThisFrame) step--;
            }
        }
        // Gamepads: the d-pad and the left stick both count, on every pad.
        int held = 0;
        foreach (var g in Gamepad.all)
        {
            var plus = vertical ? g.dpad.up : g.dpad.right;
            var minus = vertical ? g.dpad.down : g.dpad.left;
            var stickPlus = vertical ? g.leftStick.up : g.leftStick.right;
            var stickMinus = vertical ? g.leftStick.down : g.leftStick.left;
            if (plus.isPressed || stickPlus.isPressed) held = 1;
            else if (minus.isPressed || stickMinus.isPressed) held = -1;
            if (held != 0) break;
        }
        int axis = vertical ? 1 : 0;
        if (held == 0) padHeld[axis] = 0;
        else if (held != padHeld[axis])
        {
            // Just pushed: one step now, then repeat if it's still held.
            padHeld[axis] = held;
            padRepeatAt[axis] = Time.unscaledTime + 0.4f;
            step += held;
        }
        else if (Time.unscaledTime >= padRepeatAt[axis] && padLastFrame[axis] != Time.frameCount)
        {
            padRepeatAt[axis] = Time.unscaledTime + 0.15f;
            step += held;
        }
        padLastFrame[axis] = Time.frameCount;
        return step;
#elif ENABLE_LEGACY_INPUT_MANAGER
        if (vertical) return (Input.GetKeyDown(KeyCode.UpArrow) || Input.GetKeyDown(KeyCode.W) ? 1 : 0) - (Input.GetKeyDown(KeyCode.DownArrow) || Input.GetKeyDown(KeyCode.S) ? 1 : 0);
        return (Input.GetKeyDown(KeyCode.RightArrow) || Input.GetKeyDown(KeyCode.D) ? 1 : 0) - (Input.GetKeyDown(KeyCode.LeftArrow) || Input.GetKeyDown(KeyCode.A) ? 1 : 0);
#else
        return 0;
#endif
    }

#if ENABLE_INPUT_SYSTEM
    // Which way each axis (0 = left/right, 1 = up/down) is being held on a gamepad, and when it next repeats.
    static readonly int[] padHeld = new int[2];
    static readonly float[] padRepeatAt = new float[2];
    static readonly int[] padLastFrame = { -1, -1 };
#endif

    /// <summary>Esc, Enter or a gamepad's B: close a panel.</summary>
    public static bool ClosePressed
    {
        get
        {
            if (Scripted) return false;
#if ENABLE_INPUT_SYSTEM
            var k = Keyboard.current;
            var g = Gamepad.current;
            return (k != null && (k.escapeKey.wasPressedThisFrame || k.enterKey.wasPressedThisFrame || k.cKey.wasPressedThisFrame))
                || (g != null && (g.buttonEast.wasPressedThisFrame || g.buttonNorth.wasPressedThisFrame));
#elif ENABLE_LEGACY_INPUT_MANAGER
            return Input.GetKeyDown(KeyCode.Escape) || Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.C);
#else
            return false;
#endif
        }
    }

    /// <summary>Left click: capture the mouse for looking around.</summary>
    public static bool CapturePressed
    {
        get
        {
            if (Scripted) return false;
#if ENABLE_INPUT_SYSTEM
            var m = Mouse.current;
            return m != null && m.leftButton.wasPressedThisFrame;
#elif ENABLE_LEGACY_INPUT_MANAGER
            return Input.GetMouseButtonDown(0);
#else
            return false;
#endif
        }
    }

    public static bool ReleasePressed
    {
        get
        {
            if (Scripted) return false;
#if ENABLE_INPUT_SYSTEM
            var k = Keyboard.current;
            return k != null && k.escapeKey.wasPressedThisFrame;
#elif ENABLE_LEGACY_INPUT_MANAGER
            return Input.GetKeyDown(KeyCode.Escape);
#else
            return false;
#endif
        }
    }

    /// <summary>Camera turn this frame, in degrees (x = yaw, y = pitch). The camera belongs to player 1.</summary>
    public static Vector2 Look(bool mouseCaptured)
    {
        Vector2 look = Vector2.zero;
        if (Scripted) return look;
        float dt = Time.unscaledDeltaTime;
#if ENABLE_INPUT_SYSTEM
        var m = Mouse.current;
        if (m != null && (mouseCaptured || m.rightButton.isPressed))
            look += m.delta.ReadValue() * 0.12f;
        var k = Keyboard.current;
        if (k != null)
        {
            if (k.qKey.isPressed) look.x -= 110f * dt;
            if (k.eKey.isPressed) look.x += 110f * dt;
        }
        var g = PadFor(0);
        if (g != null)
        {
            Vector2 s = g.rightStick.ReadValue();
            if (s.sqrMagnitude > 0.02f) look += new Vector2(s.x * 160f, s.y * 110f) * dt;
        }
#elif ENABLE_LEGACY_INPUT_MANAGER
        if (mouseCaptured || Input.GetMouseButton(1))
            look += new Vector2(Input.GetAxis("Mouse X"), Input.GetAxis("Mouse Y")) * 1.2f;
        if (Input.GetKey(KeyCode.Q)) look.x -= 110f * dt;
        if (Input.GetKey(KeyCode.E)) look.x += 110f * dt;
#endif
        return look;
    }

    /// <summary>
    /// Player 2's camera turn this frame, in degrees (x = yaw, y = pitch), for the bear's mini screen:
    /// , and . (or numpad 4 / 6) turn, numpad 8 / 2 tilt, or the right stick of player 2's gamepad.
    /// </summary>
    public static Vector2 LookBear()
    {
        Vector2 look = Vector2.zero;
        if (Scripted) return look;
        float dt = Time.unscaledDeltaTime;
#if ENABLE_INPUT_SYSTEM
        var k = Keyboard.current;
        if (k != null)
        {
            if (k.commaKey.isPressed || k.numpad4Key.isPressed) look.x -= 110f * dt;
            if (k.periodKey.isPressed || k.numpad6Key.isPressed) look.x += 110f * dt;
            if (k.numpad8Key.isPressed) look.y += 70f * dt;
            if (k.numpad2Key.isPressed) look.y -= 70f * dt;
        }
        var g = PadFor(1);
        if (g != null)
        {
            Vector2 s = g.rightStick.ReadValue();
            if (s.sqrMagnitude > 0.02f) look += new Vector2(s.x * 160f, s.y * 110f) * dt;
        }
#elif ENABLE_LEGACY_INPUT_MANAGER
        if (Input.GetKey(KeyCode.Comma) || Input.GetKey(KeyCode.Keypad4)) look.x -= 110f * dt;
        if (Input.GetKey(KeyCode.Period) || Input.GetKey(KeyCode.Keypad6)) look.x += 110f * dt;
        if (Input.GetKey(KeyCode.Keypad8)) look.y += 70f * dt;
        if (Input.GetKey(KeyCode.Keypad2)) look.y -= 70f * dt;
#endif
        return look;
    }

    /// <summary>Mouse wheel, positive = zoom in.</summary>
    public static float Zoom
    {
        get
        {
            if (Scripted) return 0f;
#if ENABLE_INPUT_SYSTEM
            var m = Mouse.current;
            if (m == null) return 0f;
            float y = m.scroll.ReadValue().y;
            return Mathf.Abs(y) < 0.01f ? 0f : Mathf.Sign(y);
#elif ENABLE_LEGACY_INPUT_MANAGER
            return Input.GetAxis("Mouse ScrollWheel") * 10f;
#else
            return 0f;
#endif
        }
    }
}
