using UnityEngine;

/// <summary>
/// Moves a player character: run, jump, and (for the robin) flap once more in the air and glide by holding jump.
/// Player 0 is the robin, player 1 the polar bear.
/// </summary>
[RequireComponent(typeof(CharacterController))]
public class PlayerController : MonoBehaviour
{
    public int player;

    [Header("Running")]
    public float moveSpeed = 6.5f;
    public float groundAcceleration = 45f;
    public float airAcceleration = 22f;
    public float turnSpeed = 900f;
    public float waterSpeedMultiplier = 0.45f;

    [Header("Jumping")]
    public float gravity = -25f;
    public float jumpHeight = 1.7f;
    public float flapHeight = 1.4f;
    public int airFlaps = 1;
    public bool canGlide = true;
    public float coyoteTime = 0.12f;
    public float jumpBufferTime = 0.15f;
    public float glideFallSpeed = 2.5f;
    public float maxFallSpeed = 30f;
    public float killY = -15f;

    public AudioClip jumpSound, flapSound;
    public Transform cameraTransform;
    public CharacterModel Model { get; set; }
    public Vector3 SpawnPoint { get; set; }
    /// <summary>The last solid, still ground stood on (used to bring the bear back next to the robin).</summary>
    public Vector3 LastSafePosition { get; private set; }
    public bool IsGrounded { get; private set; }
    public bool IsGliding { get; private set; }
    public bool InWater => waterCount > 0;

    CharacterController cc;
    Vector3 horizontal;
    float vertical;
    float lastGroundedTime = -10f;
    float lastJumpPressedTime = -10f;
    int flapsLeft;
    bool jumping;
    bool canCutJump;
    bool wasGrounded;
    int waterCount;
    Collider groundCollider;
    BouncePad pendingBounce;
    float lastKnockback = -10f;
    float launchedUntil = -10f; // flying out of a cannon: steering is off until then

    void Awake()
    {
        cc = GetComponent<CharacterController>();
        LastSafePosition = transform.position;
    }

    void Update()
    {
        float dt = Time.deltaTime;
        if (dt <= 0f) return;

        bool active = RobinGame.Instance == null || RobinGame.Instance.Playing;

        bool fell = transform.position.y < killY;
        if (fell || (active && RobinInput.ResetPressed(player)))
        {
            if (RobinGame.Instance != null) RobinGame.Instance.Rescue(this, fell);
            else Respawn();
            return;
        }

        bool grounded = cc.isGrounded;

        // Ride along with whatever moving platform we are standing on.
        Vector3 platformDelta = Vector3.zero;
        MovingPlatform platform = null;
        if (grounded && groundCollider != null)
        {
            platform = groundCollider.GetComponentInParent<MovingPlatform>();
            if (platform != null) platformDelta = platform.Delta;
        }

        if (grounded)
        {
            lastGroundedTime = Time.time;
            flapsLeft = airFlaps;
            jumping = false;
            if (vertical < 0f) vertical = -3f;
            if (platform == null && !InWater && groundCollider != null && groundCollider.GetComponentInParent<BouncePad>() == null)
                LastSafePosition = transform.position;
        }

        // Run, relative to where the camera is looking.
        Vector2 input = active ? RobinInput.Move(player) : Vector2.zero;
        Vector3 forward = cameraTransform != null ? cameraTransform.forward : Vector3.forward;
        forward.y = 0f;
        if (forward.sqrMagnitude < 0.001f) forward = transform.forward;
        forward.Normalize();
        Vector3 right = new Vector3(forward.z, 0f, -forward.x);
        Vector3 wish = forward * input.y + right * input.x;
        if (wish.sqrMagnitude > 1f) wish.Normalize();

        float speed = moveSpeed * (InWater ? waterSpeedMultiplier : 1f);
        if (Time.time >= launchedUntil || grounded)
            horizontal = Vector3.MoveTowards(horizontal, wish * speed, (grounded ? groundAcceleration : airAcceleration) * dt);

        // Jump (with a little forgiveness), or flap in the air.
        bool pressed = active && RobinInput.JumpPressed(player);
        if (pressed) lastJumpPressedTime = Time.time;
        if (Time.time - lastJumpPressedTime <= jumpBufferTime)
        {
            if (Time.time - lastGroundedTime <= coyoteTime && !jumping)
            {
                vertical = Mathf.Max(vertical, Mathf.Sqrt(2f * jumpHeight * -gravity));
                jumping = true;
                canCutJump = true;
                grounded = false;
                lastJumpPressedTime = -10f;
                lastGroundedTime = -10f;
                Model?.Jump();
                Sfx.Play(jumpSound, 0.35f);
            }
            else if (pressed && !grounded && flapsLeft > 0)
            {
                flapsLeft--;
                vertical = Mathf.Max(vertical, Mathf.Sqrt(2f * flapHeight * -gravity));
                jumping = true;
                canCutJump = true;
                lastJumpPressedTime = -10f;
                Model?.Flap();
                Sfx.Play(flapSound, 0.35f);
            }
        }

        // Gravity. Letting go of jump early gives a shorter hop; holding it while falling glides.
        bool held = active && RobinInput.JumpHeld(player);
        float g = gravity;
        if (vertical > 0f && canCutJump && !held) g *= 2.2f;
        vertical += g * dt;

        IsGliding = false;
        if (!grounded && vertical < 0f)
        {
            if (canGlide && held && !InWater && Time.time >= launchedUntil)
            {
                vertical = Mathf.Max(vertical, -glideFallSpeed);
                IsGliding = true;
            }
            vertical = Mathf.Max(vertical, -maxFallSpeed);
        }

        // Move.
        groundCollider = null;
        pendingBounce = null;
        Vector3 motion = (horizontal + Vector3.up * vertical) * dt + platformDelta;
        CollisionFlags flags = cc.Move(motion);
        if ((flags & CollisionFlags.Above) != 0 && vertical > 0f) vertical = 0f;

        if (pendingBounce != null)
        {
            vertical = pendingBounce.launchSpeed;
            flapsLeft = airFlaps;
            jumping = true;
            canCutJump = false;
            lastGroundedTime = -10f;
            pendingBounce.Squish();
            Model?.Flap();
            Sfx.Play(Sfx.Bounce, 0.5f);
        }

        IsGrounded = cc.isGrounded;
        if (IsGrounded && !wasGrounded) Model?.Land();
        wasGrounded = IsGrounded;

        if (wish.sqrMagnitude > 0.01f)
        {
            Quaternion target = Quaternion.LookRotation(wish, Vector3.up);
            transform.rotation = Quaternion.RotateTowards(transform.rotation, target, turnSpeed * dt);
        }

        Model?.Tick(horizontal.magnitude / moveSpeed, IsGrounded, vertical, IsGliding, InWater, dt);
    }

    void OnControllerColliderHit(ControllerColliderHit hit)
    {
        if (hit.normal.y < 0.5f) return;
        groundCollider = hit.collider;
        var pad = hit.collider.GetComponentInParent<BouncePad>();
        if (pad != null && vertical <= 0.5f) pendingBounce = pad;
    }

    public void Respawn() => Teleport(SpawnPoint);

    public void Teleport(Vector3 position)
    {
        cc.enabled = false;
        transform.position = position;
        cc.enabled = true;
        horizontal = Vector3.zero;
        vertical = 0f;
        waterCount = 0;
        groundCollider = null;
        LastSafePosition = position;
    }

    /// <summary>Pushed away (by a ghost). Returns false if it happened too recently to count again.</summary>
    public bool Knockback(Vector3 away)
    {
        if (Time.time - lastKnockback < 0.8f) return false;
        lastKnockback = Time.time;
        away.y = 0f;
        if (away.sqrMagnitude < 0.01f) away = -transform.forward;
        horizontal = away.normalized * 7f;
        vertical = 7f;
        jumping = true;
        canCutJump = false;
        lastGroundedTime = -10f;
        Model?.Jump();
        return true;
    }

    /// <summary>Carried upwards (by a water jet). Called every physics step while inside it.</summary>
    public void Lift(float speed)
    {
        if (vertical >= speed) return;
        vertical = speed;
        jumping = true;
        canCutJump = false;
        lastGroundedTime = -10f;
        flapsLeft = airFlaps;
    }

    /// <summary>Fired off with a set speed (by a cannon). Steering is off for <paramref name="flightTime"/> seconds.</summary>
    public void Launch(Vector3 velocity, float flightTime)
    {
        horizontal = new Vector3(velocity.x, 0f, velocity.z);
        vertical = velocity.y;
        jumping = true;
        canCutJump = false;
        lastGroundedTime = -10f;
        flapsLeft = airFlaps;
        launchedUntil = Time.time + flightTime * 0.9f;
        Model?.Jump();
    }

    public void EnterWater() => waterCount++;
    public void ExitWater() => waterCount = Mathf.Max(0, waterCount - 1);
}

/// <summary>What a player's body needs to support so the controller can animate it.</summary>
public abstract class CharacterModel : MonoBehaviour
{
    public abstract void Jump();
    public abstract void Land();
    public abstract void Flap();
    public abstract void Tick(float speed01, bool grounded, float verticalSpeed, bool gliding, bool inWater, float dt);
}
