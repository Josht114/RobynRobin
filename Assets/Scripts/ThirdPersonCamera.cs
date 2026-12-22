using UnityEngine;

/// <summary>Orbits behind the robin. Click to capture the mouse, Esc to let it go.</summary>
public class ThirdPersonCamera : MonoBehaviour
{
    public Transform target;
    public float distance = 5.5f;
    public float minDistance = 2.5f;
    public float maxDistance = 11f;
    public float height = 0.9f;
    public float minPitch = -15f;
    public float maxPitch = 70f;

    float yaw, pitch = 18f, currentDistance;
    Vector3 pivot, pivotVelocity;

    public bool MouseCaptured => Cursor.lockState == CursorLockMode.Locked;

    public void Snap()
    {
        if (target == null) return;
        yaw = target.eulerAngles.y;
        pivot = target.position + Vector3.up * height;
        currentDistance = distance;
        Place();
    }

    void LateUpdate()
    {
        if (target == null) return;
        float dt = Time.unscaledDeltaTime;

        // On the start menu the camera slowly circles the robin instead.
        bool inMenu = RobinGame.Instance != null && !RobinGame.Instance.Playing;
        if (inMenu) yaw += 8f * dt;

        if (!inMenu && RobinInput.CapturePressed && !MouseCaptured)
        {
            Cursor.lockState = CursorLockMode.Locked;
            Cursor.visible = false;
        }
        if (RobinInput.ReleasePressed)
        {
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;
        }

        Vector2 look = inMenu ? Vector2.zero : RobinInput.Look(MouseCaptured);
        yaw += look.x;
        pitch = Mathf.Clamp(pitch - look.y, minPitch, maxPitch);
        distance = Mathf.Clamp(distance - RobinInput.Zoom * 0.8f, minDistance, maxDistance);

        pivot = Vector3.SmoothDamp(pivot, target.position + Vector3.up * height, ref pivotVelocity, 0.08f, Mathf.Infinity, dt);
        Place();
    }

    void Place()
    {
        Quaternion rot = Quaternion.Euler(pitch, yaw, 0f);
        Vector3 dir = rot * Vector3.back;

        // Pull in when something is between the camera and the robin.
        float wanted = distance;
        var hits = Physics.SphereCastAll(pivot, 0.2f, dir, distance, ~0, QueryTriggerInteraction.Ignore);
        foreach (var h in hits)
        {
            if (h.distance <= 0f || h.collider.transform.IsChildOf(target)) continue;
            wanted = Mathf.Min(wanted, h.distance);
        }
        wanted = Mathf.Max(wanted, 0.6f);
        currentDistance = wanted < currentDistance ? wanted : Mathf.MoveTowards(currentDistance, wanted, Time.unscaledDeltaTime * 6f);

        Vector3 pos = pivot + dir * currentDistance;
        pos.y = Mathf.Max(pos.y, 0.3f);
        transform.SetPositionAndRotation(pos, Quaternion.LookRotation(pivot - pos, Vector3.up));
    }
}
