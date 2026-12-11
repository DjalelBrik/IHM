import { spawn } from "child_process";
import fs from "fs/promises";
import os from "os";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PIPELINE_SCRIPT = path.join(__dirname, "agent", "run_pipeline.py");

export async function runEvaluationPipeline({ imageBuffer, url = "" }) {
  const tempPath = path.join(os.tmpdir(), `ui-eval-${Date.now()}-${Math.random().toString(36).slice(2)}.png`);
  await fs.writeFile(tempPath, imageBuffer);

  try {
    const stdout = await new Promise((resolve, reject) => {
      const proc = spawn("python", [PIPELINE_SCRIPT, tempPath, url], {
        windowsHide: true
      });

      let out = "";
      let err = "";

      proc.stdout.on("data", (chunk) => {
        out += chunk.toString();
      });

      proc.stderr.on("data", (chunk) => {
        err += chunk.toString();
      });

      proc.on("error", (spawnErr) => {
        reject(spawnErr);
      });

      proc.on("close", (code) => {
        if (code !== 0) {
          reject(new Error(err || `Python pipeline exited with code ${code}`));
        } else {
          resolve(out);
        }
      });
    });

    return JSON.parse(stdout);
  } finally {
    await fs.unlink(tempPath).catch(() => {});
  }
}
