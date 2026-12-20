package com.myengine.app;

import android.app.Activity;
import android.content.Context;
import android.opengl.GLES20;
import android.opengl.GLSurfaceView;
import android.opengl.Matrix;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.MotionEvent;

import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.FloatBuffer;
import java.nio.ShortBuffer;
import java.util.ArrayList;
import java.util.List;

import javax.microedition.khronos.egl.EGLConfig;
import javax.microedition.khronos.opengles.GL10;

public class MainActivity extends Activity {

    static class CubeEntity {
        float x, y, z;
        float rx, ry, rz;
        float scale;
        float[] color;

        CubeEntity(float x, float y, float z, float scale, float[] color) {
            this.x = x;
            this.y = y;
            this.z = z;
            this.scale = scale;
            this.color = color;
        }
    }

    static class EngineGLView extends GLSurfaceView {
        private final Renderer3D renderer;
        private float lastX = 0f;
        private float lastY = 0f;
        private long lastTapMs = 0L;

        EngineGLView(Context ctx) {
            super(ctx);
            setEGLContextClientVersion(2);
            renderer = new Renderer3D();
            setRenderer(renderer);
            setRenderMode(RENDERMODE_CONTINUOUSLY);
        }

        @Override
        public boolean onTouchEvent(MotionEvent ev) {
            float x = ev.getX();
            float y = ev.getY();
            if (ev.getActionMasked() == MotionEvent.ACTION_DOWN) {
                lastX = x;
                lastY = y;
                long now = SystemClock.uptimeMillis();
                if (now - lastTapMs < 300L) {
                    renderer.spawnCube();
                }
                lastTapMs = now;
                return true;
            } else if (ev.getActionMasked() == MotionEvent.ACTION_MOVE) {
                float dx = x - lastX;
                float dy = y - lastY;
                renderer.camYaw += dx * 0.45f;
                renderer.camPitch = Math.max(-75f, Math.min(75f, renderer.camPitch + dy * 0.45f));
                lastX = x;
                lastY = y;
                return true;
            }
            return super.onTouchEvent(ev);
        }
    }

    static class Renderer3D implements GLSurfaceView.Renderer {
        private static final String VERT_SHADER =
            "uniform mat4 uMVP;\n" +
            "attribute vec4 aPosition;\n" +
            "attribute vec4 aColor;\n" +
            "varying vec4 vColor;\n" +
            "void main() {\n" +
            "  gl_Position = uMVP * aPosition;\n" +
            "  vColor = aColor;\n" +
            "}\n";

        private static final String FRAG_SHADER =
            "precision mediump float;\n" +
            "varying vec4 vColor;\n" +
            "void main() {\n" +
            "  gl_FragColor = vColor;\n" +
            "}\n";

        private static final float[] CUBE_VERTS = {
            // Front (+Z)
            -0.5f, -0.5f,  0.5f,
             0.5f, -0.5f,  0.5f,
             0.5f,  0.5f,  0.5f,
            -0.5f,  0.5f,  0.5f,
            // Back (-Z)
            -0.5f, -0.5f, -0.5f,
            -0.5f,  0.5f, -0.5f,
             0.5f,  0.5f, -0.5f,
             0.5f, -0.5f, -0.5f
        };

        private static final short[] CUBE_INDICES = {
            0, 1, 2,  0, 2, 3, // front
            4, 5, 6,  4, 6, 7, // back
            4, 0, 3,  4, 3, 5, // left
            1, 7, 6,  1, 6, 2, // right
            3, 2, 6,  3, 6, 5, // top
            4, 7, 1,  4, 1, 0  // bottom
        };

        private FloatBuffer vertexBuffer;
        private ShortBuffer indexBuffer;
        private int programId;
        private int posHandle;
        private int colorHandle;
        private int mvpHandle;

        private final float[] projMatrix = new float[16];
        private final float[] viewMatrix = new float[16];
        private final float[] modelMatrix = new float[16];
        private final float[] vpMatrix = new float[16];
        private final float[] mvpMatrix = new float[16];

        final List<CubeEntity> cubes = new ArrayList<>();
        float camYaw = 25f;
        float camPitch = -18f;
        float camDist = 6.5f;
        private long lastMs = SystemClock.uptimeMillis();

        Renderer3D() {
            ByteBuffer vb = ByteBuffer.allocateDirect(CUBE_VERTS.length * 4);
            vb.order(ByteOrder.nativeOrder());
            vertexBuffer = vb.asFloatBuffer();
            vertexBuffer.put(CUBE_VERTS).position(0);

            ByteBuffer ib = ByteBuffer.allocateDirect(CUBE_INDICES.length * 2);
            ib.order(ByteOrder.nativeOrder());
            indexBuffer = ib.asShortBuffer();
            indexBuffer.put(CUBE_INDICES).position(0);

            cubes.add(new CubeEntity(-1.1f, 0.0f, 0.0f, 0.9f, new float[]{0.16f, 0.71f, 0.96f, 1f}));
            cubes.add(new CubeEntity( 1.1f, 0.2f, -0.8f, 0.8f, new float[]{1.00f, 0.65f, 0.15f, 1f}));
            cubes.add(new CubeEntity( 0.0f, -0.2f, 1.2f, 0.7f, new float[]{0.40f, 0.73f, 0.42f, 1f}));
        }

        void spawnCube() {
            int idx = cubes.size();
            float[][] colors = {
                {0.94f, 0.33f, 0.31f, 1f},
                {0.67f, 0.28f, 0.74f, 1f},
                {0.15f, 0.78f, 0.85f, 1f},
                {1.00f, 0.93f, 0.35f, 1f}
            };
            float ox = ((idx % 3) - 1) * 0.8f;
            float oy = 0.6f;
            float oz = ((idx % 4) - 1.5f) * 0.7f;
            cubes.add(new CubeEntity(ox, oy, oz, 0.65f, colors[idx % colors.length]));
        }

        private int compileShader(int type, String src) {
            int shader = GLES20.glCreateShader(type);
            GLES20.glShaderSource(shader, src);
            GLES20.glCompileShader(shader);
            return shader;
        }

        @Override
        public void onSurfaceCreated(GL10 gl, EGLConfig config) {
            GLES20.glClearColor(0.06f, 0.08f, 0.10f, 1.0f);
            GLES20.glEnable(GLES20.GL_DEPTH_TEST);

            int vs = compileShader(GLES20.GL_VERTEX_SHADER, VERT_SHADER);
            int fs = compileShader(GLES20.GL_FRAGMENT_SHADER, FRAG_SHADER);
            programId = GLES20.glCreateProgram();
            GLES20.glAttachShader(programId, vs);
            GLES20.glAttachShader(programId, fs);
            GLES20.glLinkProgram(programId);

            posHandle = GLES20.glGetAttribLocation(programId, "aPosition");
            colorHandle = GLES20.glGetAttribLocation(programId, "aColor");
            mvpHandle = GLES20.glGetUniformLocation(programId, "uMVP");
        }

        @Override
        public void onSurfaceChanged(GL10 gl, int width, int height) {
            GLES20.glViewport(0, 0, width, height);
            float ratio = (float) width / Math.max(1, height);
            Matrix.perspectiveM(projMatrix, 0, 60f, ratio, 0.2f, 50f);
        }

        @Override
        public void onDrawFrame(GL10 gl) {
            long now = SystemClock.uptimeMillis();
            float dt = Math.min((now - lastMs) / 1000f, 0.05f);
            lastMs = now;

            GLES20.glClear(GLES20.GL_COLOR_BUFFER_BIT | GLES20.GL_DEPTH_BUFFER_BIT);
            GLES20.glUseProgram(programId);

            double yawRad = Math.toRadians(camYaw);
            double pitchRad = Math.toRadians(camPitch);
            float cx = (float) (camDist * Math.cos(pitchRad) * Math.sin(yawRad));
            float cy = (float) (camDist * Math.sin(pitchRad));
            float cz = (float) (camDist * Math.cos(pitchRad) * Math.cos(yawRad));

            Matrix.setLookAtM(viewMatrix, 0, cx, cy, cz, 0f, 0f, 0f, 0f, 1f, 0f);
            Matrix.multiplyMM(vpMatrix, 0, projMatrix, 0, viewMatrix, 0);

            GLES20.glEnableVertexAttribArray(posHandle);
            GLES20.glVertexAttribPointer(posHandle, 3, GLES20.GL_FLOAT, false, 0, vertexBuffer);

            for (CubeEntity c : cubes) {
                c.ry += 45f * dt;
                c.rx += 22f * dt;

                Matrix.setIdentityM(modelMatrix, 0);
                Matrix.translateM(modelMatrix, 0, c.x, c.y, c.z);
                Matrix.rotateM(modelMatrix, 0, c.rx, 1f, 0f, 0f);
                Matrix.rotateM(modelMatrix, 0, c.ry, 0f, 1f, 0f);
                Matrix.scaleM(modelMatrix, 0, c.scale, c.scale, c.scale);

                Matrix.multiplyMM(mvpMatrix, 0, vpMatrix, 0, modelMatrix, 0);
                GLES20.glUniformMatrix4fv(mvpHandle, 1, false, mvpMatrix, 0);
                GLES20.glVertexAttrib4fv(colorHandle, c.color, 0);

                GLES20.glDrawElements(
                    GLES20.GL_TRIANGLES,
                    CUBE_INDICES.length,
                    GLES20.GL_UNSIGNED_SHORT,
                    indexBuffer
                );
            }

            GLES20.glDisableVertexAttribArray(posHandle);
        }
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(new EngineGLView(this));
    }
}
