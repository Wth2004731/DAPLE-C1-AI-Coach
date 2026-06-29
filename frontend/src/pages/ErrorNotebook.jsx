import { useState } from "react";
import { api } from "../api";
import AIResponseBox from "../components/AIResponseBox";

function formatList(value) {
  if (!value) return [];
  if (Array.isArray(value)) return value;
  return [value];
}

function LabeledParagraph({ label, value }) {
  if (value === null || value === undefined || value === "") return null;

  if (Array.isArray(value)) {
    return (
      <div>
        <b>{label}：</b>
        <ul className="list">
          {value.map((item, idx) => (
            <li key={idx}>{typeof item === "object" ? JSON.stringify(item, null, 2) : String(item)}</li>
          ))}
        </ul>
      </div>
    );
  }

  if (typeof value === "object") {
    return (
      <div>
        <b>{label}：</b>
        <pre>{JSON.stringify(value, null, 2)}</pre>
      </div>
    );
  }

  return <p><b>{label}：</b>{String(value)}</p>;
}

function ResultCard({ title, children }) {
  return (
    <div className="plan-item">
      <h3>{title}</h3>
      {children}
    </div>
  );
}

function AssistantResult({ result }) {
  if (!result) return null;

  const keyPoints = formatList(result.key_points);
  const fileEvidence = formatList(result.file_evidence);
  const suggestions = formatList(result.suggestions);
  const followUps = formatList(result.follow_up_questions);

  return (
    <div className="card">
      <h2>AI 回答结果</h2>
      <LabeledParagraph label="问题类型" value={result.answer_type} />
      <LabeledParagraph label="核心回答" value={result.answer_cn || result.answer} />
      <LabeledParagraph label="详细解释" value={result.detailed_explanation_cn || result.detailed_explanation} />

      {keyPoints.length > 0 && (
        <div>
          <h3>重点整理</h3>
          {keyPoints.map((item, idx) => (
            <ResultCard key={idx} title={item.title || `重点 ${idx + 1}`}>
              <LabeledParagraph label="说明" value={item.explanation_cn || item.explanation || item} />
              <LabeledParagraph label="证据" value={item.evidence} />
            </ResultCard>
          ))}
        </div>
      )}

      {fileEvidence.length > 0 && (
        <div>
          <h3>文件依据</h3>
          {fileEvidence.map((item, idx) => (
            <ResultCard key={idx} title={item.location || item.page || `依据 ${idx + 1}`}>
              <LabeledParagraph label="原文摘录" value={item.excerpt || item.text} />
              <LabeledParagraph label="解释" value={item.explanation_cn || item.explanation} />
            </ResultCard>
          ))}
        </div>
      )}

      {suggestions.length > 0 && (
        <div>
          <h3>可执行建议</h3>
          <ul className="list">
            {suggestions.map((item, idx) => (
              <li key={idx}>{typeof item === "object" ? JSON.stringify(item, null, 2) : String(item)}</li>
            ))}
          </ul>
        </div>
      )}

      {followUps.length > 0 && (
        <div>
          <h3>可以继续追问</h3>
          <ul className="list">
            {followUps.map((item, idx) => (
              <li key={idx}>{typeof item === "object" ? JSON.stringify(item, null, 2) : String(item)}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

export default function ErrorNotebook() {
  const [question, setQuestion] = useState("");
  const [fileQuestion, setFileQuestion] = useState("");
  const [selectedFile, setSelectedFile] = useState(null);
  const [chatResult, setChatResult] = useState(null);
  const [fileResult, setFileResult] = useState(null);
  const [loadingChat, setLoadingChat] = useState(false);
  const [loadingFile, setLoadingFile] = useState(false);
  const [status, setStatus] = useState("");

  async function askAI() {
    if (!question.trim()) {
      setStatus("请先输入你要问 AI 的问题。");
      return;
    }

    setLoadingChat(true);
    setStatus("AI 正在回答你的问题...");

    try {
      const res = await api.post("/api/assistant/chat", {
        question,
      });
      setChatResult(res.data);
      setStatus("AI 回答完成。");
    } catch (err) {
      setStatus("AI 问答失败。请确认后端已经新增 /api/assistant/chat 接口。 ");
      console.error(err);
    } finally {
      setLoadingChat(false);
    }
  }

  async function analyzeFile() {
    if (!selectedFile) {
      setStatus("请先选择要提交给 AI 分析的 PDF 或文档。");
      return;
    }

    if (!fileQuestion.trim()) {
      setStatus("请先输入你希望 AI 根据文件完成的任务。比如：总结重点、翻译、提取考试重点、生成论文思路。 ");
      return;
    }

    setLoadingFile(true);
    setStatus(`正在上传并分析文件：${selectedFile.name}`);

    try {
      const formData = new FormData();
      formData.append("file", selectedFile);
      formData.append("question", fileQuestion);

      const res = await api.post("/api/assistant/file", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });

      setFileResult(res.data);
      setStatus("文件分析完成。");
    } catch (err) {
      setStatus("文件分析失败。请确认后端已经新增 /api/assistant/file 接口。 ");
      console.error(err);
    } finally {
      setLoadingFile(false);
    }
  }

  return (
    <div>
      <h1>AI 资料助手</h1>
      <p>
        这里不再是错误本，而是一个可以直接调用 AI 的资料助手。你可以直接提问，也可以上传 PDF / 文档，再提出具体要求，让 AI 帮你总结、翻译、提取重点、分析论文、整理复习资料或解决文件中的问题。
      </p>

      <div className="grid-2">
        <div className="card">
          <h2>第一部分：直接问 AI</h2>
          <p className="small">
            适合查资料、问葡语语法、翻译、写作表达、DAPLE C1 备考、论文思路、学习计划等问题。
          </p>

          <h3>你的问题</h3>
          <textarea
            rows={10}
            value={question}
            onChange={e => setQuestion(e.target.value)}
            placeholder="例如：葡萄牙语中 embora 和 apesar de 的区别是什么？请结合 DAPLE C1 写作给例句。"
          />

          <button onClick={askAI} disabled={loadingChat || !question.trim()}>
            提交给 AI
          </button>
        </div>

        <div className="card">
          <h2>第二部分：上传文件并让 AI 处理</h2>
          <p className="small">
            适合提交 PDF、教材、论文、样卷、说明文档等。上传后输入你的要求，AI 会基于文件内容回答。
          </p>

          <h3>上传文件</h3>
          <input
            type="file"
            accept="application/pdf,.pdf,.doc,.docx,.txt,.md"
            onChange={e => setSelectedFile(e.target.files?.[0] || null)}
          />

          {selectedFile && (
            <p className="small">已选择：{selectedFile.name}</p>
          )}

          <h3>你希望 AI 根据文件做什么</h3>
          <textarea
            rows={8}
            value={fileQuestion}
            onChange={e => setFileQuestion(e.target.value)}
            placeholder="例如：帮我总结这份 PDF 的核心重点；提取 DAPLE C1 考点；把第 3 页内容翻译成中文；根据这篇文章整理论文写作思路。"
          />

          <button onClick={analyzeFile} disabled={loadingFile || !selectedFile || !fileQuestion.trim()}>
            上传并让 AI 分析
          </button>
        </div>
      </div>

      {status && <p className="small">{status}</p>}

      <AssistantResult result={chatResult} />
      <AssistantResult result={fileResult} />

      {(chatResult || fileResult) && (
        <details className="card">
          <summary>原始 AI JSON 输出（调试用）</summary>
          <AIResponseBox data={{ chatResult, fileResult }} />
        </details>
      )}
    </div>
  );
}
