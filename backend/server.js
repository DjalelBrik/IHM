import express from "express";
import cors from "cors";
import multer from "multer";
import { runEvaluationPipeline } from "./coordinator.js";

const app = express();
const upload = multer({
  storage: multer.memoryStorage(),
  limits: { fileSize: 10 * 1024 * 1024 }
});

app.use(cors());
app.use(express.json());

app.get("/api/health", (_req, res) => {
  res.json({ status: "ok" });
});

app.post("/api/evaluate", upload.single("screenshot"), async (req, res) => {
  try {
    if (!req.file) {
      return res.status(400).json({ error: "Please upload a screenshot image." });
    }
    const url = req.body?.url || "";
    const result = await runEvaluationPipeline({
      imageBuffer: req.file.buffer,
      url
    });
    res.json(result);
  } catch (err) {
    res.status(500).json({ error: err.message || "Evaluation failed." });
  }
});

const PORT = process.env.PORT || 5000;
app.listen(PORT, () => {
  console.log(`Express usability evaluator running on http://localhost:${PORT}`);
});
