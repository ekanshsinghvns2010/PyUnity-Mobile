#include <jni.h>
#include <string>
#include <vector>
#include <cmath>

namespace {
struct NativeBody {
    float x = 0.0f;
    float y = 0.75f;
    float z = 0.0f;
    float vx = 0.0f;
    float vy = 0.0f;
    float vz = 0.0f;
    float mass = 1.0f;
    bool useGravity = true;
};

std::vector<NativeBody> g_bodies;
}

extern "C" {

JNIEXPORT void JNICALL
Java_com_pyunity_mobile_NativeBridge_nativeResetBodies(JNIEnv*, jobject, jint count) {
    g_bodies.assign(static_cast<size_t>(count > 0 ? count : 0), NativeBody{});
}

JNIEXPORT void JNICALL
Java_com_pyunity_mobile_NativeBridge_nativeSetBody(
    JNIEnv*, jobject, jint index,
    jfloat x, jfloat y, jfloat z,
    jfloat mass, jboolean useGravity
) {
    if (index < 0) return;
    size_t idx = static_cast<size_t>(index);
    if (idx >= g_bodies.size()) {
        g_bodies.resize(idx + 1);
    }
    g_bodies[idx].x = x;
    g_bodies[idx].y = y;
    g_bodies[idx].z = z;
    g_bodies[idx].vx = 0.0f;
    g_bodies[idx].vy = 0.0f;
    g_bodies[idx].vz = 0.0f;
    g_bodies[idx].mass = mass > 0.01f ? mass : 1.0f;
    g_bodies[idx].useGravity = (useGravity == JNI_TRUE);
}

JNIEXPORT void JNICALL
Java_com_pyunity_mobile_NativeBridge_nativeStepPhysics(JNIEnv*, jobject, jfloat dt) {
    if (dt <= 0.0f) return;
    for (auto& b : g_bodies) {
        if (b.useGravity) {
            b.vy -= 9.81f * dt;
        }
        b.x += b.vx * dt;
        b.y += b.vy * dt;
        b.z += b.vz * dt;
        if (b.y < 0.5f) {
            b.y = 0.5f;
            b.vy = -b.vy * 0.35f;
            if (std::fabs(b.vy) < 0.2f) b.vy = 0.0f;
        }
    }
}

JNIEXPORT jfloatArray JNICALL
Java_com_pyunity_mobile_NativeBridge_nativeGetBodyPos(JNIEnv* env, jobject, jint index) {
    jfloatArray out = env->NewFloatArray(3);
    float vals[3] = {0.0f, 0.75f, 0.0f};
    if (index >= 0 && static_cast<size_t>(index) < g_bodies.size()) {
        const auto& b = g_bodies[static_cast<size_t>(index)];
        vals[0] = b.x;
        vals[1] = b.y;
        vals[2] = b.z;
    }
    env->SetFloatArrayRegion(out, 0, 3, vals);
    return out;
}

}
