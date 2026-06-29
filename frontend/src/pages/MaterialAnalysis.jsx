import { useEffect, useState } from "react";
import { api } from "../api";
import SectionCard from "../components/SectionCard";

function getSourceLabel(item = {}) {
  if (item.manual_check_required) {
    return {
      icon: "⚠️",
      text: "需要人工核对",
      className: "source-badge warning",
    };
  }

  if (item.source_type === "textbook_based") {
    return {
      icon: "📘",
      text: "教材依据",
      className: "source-badge textbook",
    };
  }

  if (item.source_type === "sample_exam_based") {
    return {
      icon: "📝",
      text: "样卷依据",
      className: "source-badge sample",
    };
  }

  if (item.source_type === "combined_inference") {
    return {
      icon: "🔎",
      text: "综合推断",
      className: "source-badge inference",
    };
  }

  if (item.source_type === "ai_generated_extension") {
    return {
      icon: "🤖",
      text: "AI 生成补充",
      className: "source-badge ai",
    };
  }

  return {
    icon: "❔",
    text: "来源不确定",
    className: "source-badge uncertain",
  };
}

function SourceBadge({ item }) {
  const label = getSourceLabel(item);
  return <span className={label.className}>{label.icon} {label.text}</span>;
}

function EvidenceText({ item }) {
  const evidence = item?.source_evidence || item?.evidence || item?.reason || "";
  if (!evidence) return null;

  return (
    <p className="source-evidence">
      <b>证据 / 说明：</b>{evidence}
    </p>
  );
}

function EmptyHint({ children }) {
  return <p className="small">{children}</p>;
}

function ResultCard({ title, item, children }) {
  return (
    <div className={item?.manual_check_required ? "plan-item needs-check" : "plan-item"}>
      <div className="plan-item-header">
        {title && <b>{title}</b>}
        <SourceBadge item={item || {}} />
      </div>
      {children}
      <EvidenceText item={item} />
      {item?.manual_check_required && (
        <p className="manual-warning">
          使用前请回到原 PDF 核对：该内容可能包含页码、章节、Activity、Audio、题号、字数或考试时间等未确认信息。
        </p>
      )}
    </div>
  );
}

function formatList(value) {
  if (!value) return [];
  if (Array.isArray(value)) return value;
  if (typeof value === "string") return [value];
  return [];
}

function joinList(value) {
  return formatList(value).filter(Boolean).join("、");
}

function getText(value, fallback = "暂无") {
  if (value === null || value === undefined || value === "") return fallback;
  if (Array.isArray(value)) return joinList(value) || fallback;
  if (typeof value === "object") return JSON.stringify(value, null, 2);
  return String(value);
}

function normalizeSourceItem(item = {}, sourceType = "sample_exam_based", evidence = "来自上传样卷的 AI 分析结果。") {
  return {
    ...item,
    source_type: item.source_type || sourceType,
    source_evidence: item.source_evidence || item.sample_exam_evidence || item.evidence || evidence,
  };
}

function LabeledParagraph({ label, value }) {
  return <p><b>{label}：</b>{getText(value)}</p>;
}

function BulletList({ items }) {
  const normalized = formatList(items);
  if (normalized.length === 0) return <EmptyHint>暂无。</EmptyHint>;

  return (
    <ul className="list">
      {normalized.map((item, idx) => <li key={idx}>{getText(item)}</li>)}
    </ul>
  );
}

export default function MaterialAnalysis() {
  const [textbook, setTextbook] = useState(null);
  const [selectedTextbookFiles, setSelectedTextbookFiles] = useState([]);
  const [sampleExam, setSampleExam] = useState(null);
  const [textbookId, setTextbookId] = useState(null);
  const [textbookParts, setTextbookParts] = useState([]);
  const [sampleExamId, setSampleExamId] = useState(null);
  const [textbookResult, setTextbookResult] = useState(null);
  const [sampleResult, setSampleResult] = useState(null);
  const [focusResult, setFocusResult] = useState(null);
  const [planResult, setPlanResult] = useState(null);
  const [result, setResult] = useState(null);
  const [status, setStatus] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadPersistedAnalysisResults();
  }, []);

  async function loadPersistedAnalysisResults() {
    try {
      const historyRes = await api.get("/api/analysis/history");
      const rows = historyRes.data || [];

      const textbookPartRows = rows
        .filter(row => row.analysis_type === "textbook_part_analysis")
        .sort((a, b) => a.id - b.id);

      if (textbookPartRows.length > 0) {
        setTextbookParts(textbookPartRows.map((row, idx) => ({
          file_id: row.file_id,
          name: row.result_json?.material_name || `教材分卷 ${idx + 1}`,
          result: row.result_json,
        })));
      }

      const latestMergedTextbook = rows.find(row => row.analysis_type === "textbook_merged_analysis");
      const latestTextbookPart = rows.find(row => row.analysis_type === "textbook_part_analysis");
      const latestSample = rows.find(row => row.analysis_type === "sample_exam_structure");
      const latestFocus = rows.find(row => row.analysis_type === "exam_focus");

      if (latestMergedTextbook?.result_json) {
        setTextbookResult(latestMergedTextbook.result_json);
      } else if (latestTextbookPart?.result_json) {
        setTextbookResult(latestTextbookPart.result_json);
      }

      if (latestSample?.result_json) {
        setSampleResult(latestSample.result_json);
      }

      if (latestFocus?.result_json) {
        setFocusResult(latestFocus.result_json);
      }

      try {
        const planRes = await api.get("/api/plan/");
        if (Array.isArray(planRes.data) && planRes.data.length > 0) {
          setPlanResult({ days: planRes.data });
        }
      } catch (planErr) {
        console.warn("No persisted plan loaded", planErr);
      }

      if (rows.length > 0) {
        setStatus("已自动加载上次保存的教材分析、样卷分析、考试重点或15天计划。刷新页面后结果不会丢失。 ");
      }
    } catch (err) {
      console.warn("No persisted analysis history loaded", err);
    }
  }

  async function upload(file, fileType) {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("file_type", fileType);
    const res = await api.post("/api/materials/upload", formData);
    return res.data;
  }

  function handleSelectTextbookFiles(event) {
    const files = Array.from(event.target.files || [])
      .filter(file => file.name.toLowerCase().endsWith(".pdf"))
      .sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true, sensitivity: "base" }));

    setSelectedTextbookFiles(files);
    setTextbook(files[0] || null);

    if (files.length > 0) {
      setStatus(`已选择 ${files.length} 个教材分卷。点击“批量上传并逐一分析教材分卷”后，系统会按文件名顺序逐个分析。`);
    }
  }

  async function handleUploadTextbook() {
    const filesToUpload = selectedTextbookFiles.length > 0 ? selectedTextbookFiles : (textbook ? [textbook] : []);
    if (filesToUpload.length === 0) return;

    setLoading(true);
    setStatus(`正在逐一上传并分析 ${filesToUpload.length} 个教材分卷 PDF，请不要关闭页面...`);

    try {
      const uploadedParts = [];

      for (let index = 0; index < filesToUpload.length; index += 1) {
        const file = filesToUpload[index];
        setStatus(`正在处理教材分卷 ${index + 1}/${filesToUpload.length}：${file.name}`);

        const data = await upload(file, "textbook");
        setTextbookId(data.file_id);

        const analysisRes = await api.post(`/api/analysis/textbook-part/${data.file_id}`);
        const partRecord = {
          file_id: data.file_id,
          name: file.name,
          result: analysisRes.data,
        };

        uploadedParts.push(partRecord);
        setTextbookResult(analysisRes.data);
        setResult(analysisRes.data);
        setTextbookParts(prev => [...prev, partRecord]);
      }

      setStatus(`已完成 ${uploadedParts.length} 个教材分卷分析。请点击“生成整本教材总分析”，然后重新生成考试重点和15天计划。`);
    } catch (err) {
      setStatus("教材分卷上传或分析失败，请查看后端终端报错。已完成的分卷会保留在列表中。");
      console.error(err);
    } finally {
      setLoading(false);
    }
  }

  async function handleUploadSampleExam() {
    if (!sampleExam) return;

    setLoading(true);
    setStatus("正在上传样卷 PDF，并自动分析题型、考试部分、高频考点和缺失部分...");
    try {
      const data = await upload(sampleExam, "sample_exam");
      setSampleExamId(data.file_id);

      const analysisRes = await api.post(`/api/analysis/sample-exam/${data.file_id}`);
      setSampleResult(analysisRes.data);
      setResult(analysisRes.data);

      setStatus("样卷上传并分析完成。下方已生成样卷分析结果。");
    } catch (err) {
      setStatus("样卷上传或分析失败，请查看后端终端报错。");
      console.error(err);
    } finally {
      setLoading(false);
    }
  }

  async function runStep(label, fn, onSuccess) {
    setLoading(true);
    setStatus(label);
    try {
      const res = await fn();
      setResult(res.data);
      if (onSuccess) onSuccess(res.data);
      setStatus(label + " 完成。");
    } catch (err) {
      setStatus(label + " 失败，请查看后端终端报错。");
      console.error(err);
    } finally {
      setLoading(false);
    }
  }

  async function analyzeTextbook() {
    await runStep(
      "AI 正在分析教材：识别章节、页码范围、技能对应和 15 天使用建议",
      () => api.post(`/api/analysis/textbook-part/${textbookId}`),
      setTextbookResult
    );
  }

  async function mergeTextbookParts() {
    await runStep(
      "AI 正在合并所有教材分卷，生成整本教材总分析。完成后请重新生成考试重点和15天计划",
      () => api.post("/api/analysis/merge-textbook"),
      setTextbookResult
    );
  }

  async function analyzeSampleExam() {
    await runStep(
      "AI 正在分析样卷：识别题型、考试部分、高频考点和缺失部分",
      () => api.post(`/api/analysis/sample-exam/${sampleExamId}`),
      setSampleResult
    );
  }

  async function buildFocus() {
    await runStep(
      "AI 正在整合教材与样卷，生成考试重点",
      () => api.post("/api/analysis/build-focus"),
      setFocusResult
    );
  }

  async function generatePlan() {
    await runStep(
      "AI 正在根据教材、样卷和考试重点生成 15 天计划",
      () => api.post("/api/analysis/generate-plan"),
      setPlanResult
    );
  }

  async function oneClickAnalyzeAll() {
    const textbookFiles = selectedTextbookFiles.length > 0
      ? selectedTextbookFiles
      : (textbook ? [textbook] : []);

    if (textbookFiles.length === 0) {
      setStatus("请先在教材区域选择一个或多个教材分卷 PDF。建议一次选择 part_01 到 part_06。");
      return;
    }

    if (!sampleExam) {
      setStatus("请先在样卷区域选择 DAPLE C1 样卷 PDF。");
      return;
    }

    setLoading(true);
    setStatus(`一键分析开始：准备处理 ${textbookFiles.length} 个教材分卷和 1 个样卷。`);

    try {
      setTextbookParts([]);
      setTextbookResult(null);
      setSampleResult(null);
      setFocusResult(null);
      setPlanResult(null);
      setResult(null);

      const uploadedParts = [];

      for (let index = 0; index < textbookFiles.length; index += 1) {
        const file = textbookFiles[index];
        setStatus(`步骤 1/5：正在上传并分析教材分卷 ${index + 1}/${textbookFiles.length}：${file.name}`);

        const uploadData = await upload(file, "textbook");
        setTextbookId(uploadData.file_id);

        const analysisRes = await api.post(`/api/analysis/textbook-part/${uploadData.file_id}`);
        const partRecord = {
          file_id: uploadData.file_id,
          name: file.name,
          result: analysisRes.data,
        };

        uploadedParts.push(partRecord);
        setTextbookParts([...uploadedParts]);
        setTextbookResult(analysisRes.data);
        setResult(analysisRes.data);
      }

      setStatus("步骤 2/5：正在合并所有教材分卷，生成整本教材总分析。");
      const mergedTextbookRes = await api.post("/api/analysis/merge-textbook");
      setTextbookResult(mergedTextbookRes.data);
      setResult(mergedTextbookRes.data);

      setStatus(`步骤 3/5：正在上传并逐题分析样卷：${sampleExam.name}`);
      const sampleUploadData = await upload(sampleExam, "sample_exam");
      setSampleExamId(sampleUploadData.file_id);

      const sampleAnalysisRes = await api.post(`/api/analysis/sample-exam/${sampleUploadData.file_id}`);
      setSampleResult(sampleAnalysisRes.data);
      setResult(sampleAnalysisRes.data);

      setStatus("步骤 4/5：正在整合整本教材总分析与样卷分析，生成全部考试重点。");
      const focusRes = await api.post("/api/analysis/build-focus");
      setFocusResult(focusRes.data);
      setResult(focusRes.data);

      setStatus("步骤 5/5：正在根据考试重点生成 15 天冲刺计划。");
      const planRes = await api.post("/api/analysis/generate-plan");
      setPlanResult(planRes.data);
      setResult(planRes.data);

      setStatus(`一键分析全部完成：已分析 ${uploadedParts.length} 个教材分卷，已生成整本教材总分析、样卷分析、考试重点和 15 天计划。结果已保存，刷新页面后会自动加载。`);
    } catch (err) {
      setStatus("一键分析失败。请查看后端终端报错；已经完成的分卷或结果会保留。");
      console.error(err);
    } finally {
      setLoading(false);
    }
  }

  const textbookSections = textbookResult?.chapter_analysis || textbookResult?.sections || [];
  const textbookPageRangeMap = textbookResult?.page_range_map || [];
  const textbookActivityAnalysis = textbookResult?.activity_analysis || [];
  const textbookSkillFocusMap = textbookResult?.skill_focus_map || null;
  const textbookFifteenDayStrategy = textbookResult?.fifteen_day_textbook_strategy || [];
  const textbookMustReview = textbookResult?.must_review_before_exam || [];
  const textbookUncertainItems = textbookResult?.manual_check_items || textbookResult?.uncertain_items || [];

  const expectedExamSections = ["reading", "writing", "listening", "speaking"];
  const sampleParts = sampleResult?.parts || [];
  const sampleOverallSummary = sampleResult?.overall_summary || null;
  const sampleTextBlocks = sampleResult?.text_blocks || [];
  const sampleQuestionGroups = sampleResult?.question_group_analysis || [];
  const sampleQuestionByQuestion = sampleResult?.question_by_question_analysis || [];
  const sampleFifteenDayStrategy = sampleResult?.fifteen_day_strategy_from_this_sample || [];
  const sampleMissingOrUncertainItems = sampleResult?.missing_or_uncertain_items || [];

  const rawDetectedSections =
    sampleOverallSummary?.detected_sections ||
    sampleResult?.uploaded_sample_scope?.detected_sections ||
    sampleResult?.data_scope?.sample_exam_scope?.detected_sections ||
    [];

  const detectedSections = rawDetectedSections.length > 0
    ? rawDetectedSections
    : Array.from(new Set(sampleParts.map(p => p.part || p.section).filter(Boolean)));

  const rawMissingSections =
    sampleOverallSummary?.missing_sections ||
    sampleResult?.uploaded_sample_scope?.missing_sections ||
    sampleResult?.data_scope?.sample_exam_scope?.missing_sections ||
    [];

  const missingSections = rawMissingSections.length > 0
    ? rawMissingSections
    : expectedExamSections.filter(section => !detectedSections.includes(section));

  const rawHighFrequencyTypes = sampleResult?.high_frequency_task_types || [];

  const highFrequencyTypes = Array.isArray(rawHighFrequencyTypes)
    ? rawHighFrequencyTypes
    : Object.entries(rawHighFrequencyTypes).flatMap(([section, items]) =>
        formatList(items).map(taskType => ({
          section,
          task_type: taskType,
          source_type: "sample_exam_based",
          source_evidence: `来自上传样卷中 ${section} 部分的题型识别结果。`,
          training_suggestion: "建议结合样卷原题进行限时训练，并整理错题原因。"
        }))
      );

  const focusPoints = focusResult?.focus_points || [];
  const mustPracticeTasks = focusResult?.must_practice_tasks || [];
  const planDays = planResult?.days || [];

  return (
    <div>
      <h1>DAPLE C1 考前 15 天 AI 备考中心</h1>

      <SectionCard title="页面说明：先分析教材，再分析样卷，最后生成 15 天计划">
        <p>
          这个页面分成两条主线：第一部分是结合备考教材，分析每一章、每一页大概对应什么训练内容；第二部分是结合考试样卷，分析真实题型、高频能力和缺失部分。最后系统会综合两部分结果，生成 15 天冲刺计划。
        </p>
        <div className="source-legend">
          <span className="source-badge textbook">📘 教材依据</span>
          <span className="source-badge sample">📝 样卷依据</span>
          <span className="source-badge inference">🔎 综合推断</span>
          <span className="source-badge warning">⚠️ 需要人工核对</span>
          <span className="source-badge ai">🤖 AI 生成补充</span>
        </div>
      </SectionCard>

      <div className="grid">
        <SectionCard title="第一部分：教材分析">
          <p>
            教材页数较多时，请按分卷逐一上传和分析。每个分卷会单独识别章节、页码、活动、答案、音频转写和训练价值；所有分卷分析完成后，再点击“生成整本教材总分析”，然后重新生成考试重点和15天计划。
          </p>
          <div className="source-evidence">
            <p><b>方式一：一次选择多个 PDF 分卷</b></p>
            <p className="small">点击选择文件后，在文件窗口中用 Shift 或 Command 同时选中 part_01 到 part_06，再点击打开。</p>
            <input
              type="file"
              accept="application/pdf"
              multiple
              onChange={handleSelectTextbookFiles}
            />
          </div>

          <div className="source-evidence">
            <p><b>方式二：直接选择教材分卷文件夹</b></p>
            <p className="small">如果浏览器支持，直接选择包含 part_01 到 part_06 的 daple_split 文件夹，系统会自动筛选 PDF 并按文件名排序。</p>
            <input
              type="file"
              multiple
              webkitdirectory="true"
              directory="true"
              onChange={handleSelectTextbookFiles}
            />
          </div>
          {selectedTextbookFiles.length > 0 && (
            <div className="source-evidence">
              <b>本次已选择教材分卷：</b>
              <ul className="list">
                {selectedTextbookFiles.map((file, idx) => (
                  <li key={`${file.name}-${idx}`}>{idx + 1}. {file.name}</li>
                ))}
              </ul>
            </div>
          )}
          {textbookId && <p className="small">教材文件 ID：{textbookId}</p>}
          <button onClick={handleUploadTextbook} disabled={selectedTextbookFiles.length === 0 || loading}>1. 仅批量上传并逐一分析 {selectedTextbookFiles.length || 0} 个教材分卷</button>
          <button onClick={analyzeTextbook} disabled={!textbookId || loading}>2. 重新分析最近一个分卷</button>
          <button onClick={mergeTextbookParts} disabled={textbookParts.length === 0 || loading}>3. 生成整本教材总分析</button>

          {textbookParts.length > 0 && (
            <div className="source-evidence">
              <b>已分析教材分卷：</b>
              <ul className="list">
                {textbookParts.map((part, idx) => (
                  <li key={`${part.file_id}-${idx}`}>{idx + 1}. {part.name}（文件 ID：{part.file_id}）</li>
                ))}
              </ul>
            </div>
          )}
        </SectionCard>

        <SectionCard title="第二部分：样卷分析">
          <p>
            上传 DAPLE C1 样卷或真题。AI 会识别阅读、写作、听力、口语部分，分析题型、能力要求、高频考点，并提示哪些部分当前样卷没有覆盖。
          </p>
          <input type="file" accept="application/pdf" onChange={e => setSampleExam(e.target.files[0])} />
          {sampleExam && <p className="small">已选择样卷：{sampleExam.name}</p>}
          {sampleExamId && <p className="small">样卷文件 ID：{sampleExamId}</p>}
          <button onClick={handleUploadSampleExam} disabled={!sampleExam || loading}>1. 上传并自动分析样卷 PDF</button>
          <button onClick={analyzeSampleExam} disabled={!sampleExamId || loading}>2. AI 分析样卷</button>
        </SectionCard>
      </div>

      <SectionCard title="第三部分：整合教材与样卷，生成考前重点和 15 天计划">
        <p>
          推荐直接使用“一键分析全部重点并生成15天计划”：系统会自动批量分析教材分卷、合并整本教材、分析样卷、生成考试重点并生成15天计划。只要重新分析教材分卷、整本教材或样卷，旧的考试重点和旧计划都会失效，需要重新生成。
        </p>
        <button
          onClick={oneClickAnalyzeAll}
          disabled={loading || selectedTextbookFiles.length === 0 || !sampleExam}
        >
          一键分析全部重点并生成15天计划
        </button>
        <button onClick={buildFocus} disabled={loading}>3. 生成考试重点</button>
        <button onClick={generatePlan} disabled={loading}>4. 生成 15 天计划</button>
        <p className="small">{status}</p>
      </SectionCard>

      {textbookResult && (
        <SectionCard title={textbookResult.analysis_type === "textbook_merged_analysis" ? "整本教材总分析：这本教材应该怎么用" : "教材分卷分析结果：当前分卷应该怎么用"}>
          {textbookResult.regeneration_message && (
            <p className="manual-warning">{textbookResult.regeneration_message}</p>
          )}

          {textbookResult.overall_summary && (
            <ResultCard
              title={textbookResult.material_name || "教材总体判断"}
              item={{ ...textbookResult.overall_summary, source_type: "textbook_based" }}
            >
              <LabeledParagraph label="教材用途" value={textbookResult.overall_summary.what_this_book_is_for_cn} />
              <LabeledParagraph label="如何支持 DAPLE C1" value={textbookResult.overall_summary.how_it_supports_daple_c1_cn} />
              <LabeledParagraph label="15天最佳使用方式" value={textbookResult.overall_summary.best_use_in_15_days_cn} />
              <LabeledParagraph label="必须使用部分" value={textbookResult.overall_summary.must_use_parts} />
              <LabeledParagraph label="可选部分" value={textbookResult.overall_summary.optional_parts} />
              <LabeledParagraph label="需要核对部分" value={textbookResult.overall_summary.parts_requiring_manual_check} />
            </ResultCard>
          )}

          {textbookSections.length === 0 && <EmptyHint>当前教材分析结果中没有识别到明确章节。请检查 PDF 是否成功提取，或先逐个分析教材分卷。</EmptyHint>}

          {textbookSections.length > 0 && (
            <div>
              <h3>章节分析</h3>
              {textbookSections.map((s, idx) => (
                <ResultCard
                  key={idx}
                  title={s.chapter_title || s.section_title || `教材部分 ${idx + 1}`}
                  item={{ ...s, source_type: s.source_type || "textbook_based" }}
                >
                  <LabeledParagraph label="章节编号" value={s.chapter_number} />
                  <LabeledParagraph label="页码范围" value={s.page_range || `${s.page_start || "?"}–${s.page_end || "?"}`} />
                  <LabeledParagraph label="主要目的" value={s.main_purpose_cn} />
                  <LabeledParagraph label="主要内容" value={s.main_content_cn || s.description} />
                  <LabeledParagraph label="对应考试能力" value={s.daple_skills_targeted || s.exam_part || s.skill} />
                  <LabeledParagraph label="支持考试部分" value={s.exam_parts_supported} />
                  <LabeledParagraph label="为什么对 C1 重要" value={s.why_important_for_c1_cn} />
                  <LabeledParagraph label="如何学习本章" value={s.how_to_study_this_chapter_cn || s.how_to_use_in_15_days} />
                  <LabeledParagraph label="优先级" value={s.priority} />
                  <LabeledParagraph label="预计学习时间" value={s.estimated_study_time_minutes ? `${s.estimated_study_time_minutes} 分钟` : null} />
                </ResultCard>
              ))}
            </div>
          )}

          {textbookPageRangeMap.length > 0 && (
            <div>
              <h3>页码范围地图</h3>
              {textbookPageRangeMap.map((item, idx) => (
                <ResultCard
                  key={idx}
                  title={`${item.pages || `页段 ${idx + 1}`}｜${item.section_or_topic || "主题未明确"}`}
                  item={{ ...item, source_type: item.source_type || "textbook_based" }}
                >
                  <LabeledParagraph label="内容类型" value={item.content_type} />
                  <LabeledParagraph label="主要内容" value={item.main_content_cn} />
                  <LabeledParagraph label="相关活动" value={item.related_activities} />
                  <LabeledParagraph label="对应技能" value={item.daple_skill} />
                  <LabeledParagraph label="考试部分" value={item.exam_part} />
                  <LabeledParagraph label="推荐使用方式" value={item.recommended_use_cn} />
                  <LabeledParagraph label="优先级" value={item.priority} />
                </ResultCard>
              ))}
            </div>
          )}

          {textbookActivityAnalysis.length > 0 && (
            <div>
              <h3>活动 / 练习分析</h3>
              {textbookActivityAnalysis.map((activity, idx) => (
                <ResultCard
                  key={idx}
                  title={activity.activity_id || activity.activity_title_or_prompt || `活动 ${idx + 1}`}
                  item={{ ...activity, source_type: activity.source_type || "textbook_based" }}
                >
                  <LabeledParagraph label="页码" value={activity.page_or_page_range} />
                  <LabeledParagraph label="活动类型" value={activity.activity_type} />
                  <LabeledParagraph label="原始指令摘录" value={activity.original_instruction_excerpt || activity.activity_title_or_prompt} />
                  <LabeledParagraph label="训练内容" value={activity.what_it_trains_cn} />
                  <LabeledParagraph label="对应考试部分" value={activity.daple_exam_part} />
                  <LabeledParagraph label="为什么重要" value={activity.why_it_matters_for_c1_cn} />
                  <LabeledParagraph label="怎么做" value={activity.how_to_do_it_cn} />
                  <LabeledParagraph label="预期产出" value={activity.expected_output_cn} />
                  <LabeledParagraph label="复盘方法" value={activity.suggested_review_method_cn} />
                  <LabeledParagraph label="优先级" value={activity.priority} />
                </ResultCard>
              ))}
            </div>
          )}

          {textbookSkillFocusMap && (
            <div>
              <h3>DAPLE C1 技能训练地图</h3>
              {Object.entries(textbookSkillFocusMap).map(([skill, item]) => (
                <ResultCard
                  key={skill}
                  title={skill}
                  item={{ ...(item || {}), source_type: "textbook_based" }}
                >
                  <LabeledParagraph label="相关页码" value={item?.related_pages} />
                  <LabeledParagraph label="相关活动" value={item?.related_activities} />
                  <LabeledParagraph label="训练内容" value={item?.what_to_train_cn} />
                  <LabeledParagraph label="15天训练方式" value={item?.how_to_train_in_15_days_cn} />
                </ResultCard>
              ))}
            </div>
          )}

          {textbookFifteenDayStrategy.length > 0 && (
            <div>
              <h3>基于教材的 15 天使用方案</h3>
              {textbookFifteenDayStrategy.map((item, idx) => (
                <ResultCard
                  key={idx}
                  title={item.day_range || `阶段 ${idx + 1}`}
                  item={{ ...item, source_type: "textbook_based" }}
                >
                  <LabeledParagraph label="学习重点" value={item.study_focus} />
                  <LabeledParagraph label="使用页码" value={item.pages_to_use} />
                  <LabeledParagraph label="使用活动" value={item.activities_to_use} />
                  <LabeledParagraph label="具体做法" value={item.what_to_do_cn} />
                  <LabeledParagraph label="预期产出" value={item.expected_output_cn} />
                </ResultCard>
              ))}
            </div>
          )}

          {textbookMustReview.length > 0 && (
            <div>
              <h3>考前必须复习内容</h3>
              {textbookMustReview.map((item, idx) => (
                <ResultCard key={idx} title={item.item || `复习项 ${idx + 1}`} item={{ ...item, source_type: "textbook_based" }}>
                  <LabeledParagraph label="页码" value={item.pages} />
                  <LabeledParagraph label="原因" value={item.reason_cn} />
                  <LabeledParagraph label="复习方法" value={item.how_to_review_cn} />
                  <LabeledParagraph label="优先级" value={item.priority} />
                </ResultCard>
              ))}
            </div>
          )}

          {textbookUncertainItems.length > 0 && (
            <div>
              <h3>教材中需要人工核对的内容</h3>
              {textbookUncertainItems.map((item, idx) => (
                <ResultCard key={idx} title={item.item || `不确定项 ${idx + 1}`} item={{ ...item, source_type: "textbook_based", manual_check_required: true }}>
                  <LabeledParagraph label="原因" value={item.reason} />
                  <LabeledParagraph label="建议核对" value={item.suggested_manual_check} />
                </ResultCard>
              ))}
            </div>
          )}
        </SectionCard>
      )}

      {sampleResult && (
        <SectionCard title="样卷分析结果：考试样卷重点讲解">
          {sampleOverallSummary && (
            <div>
              <h3>样卷总体判断</h3>
              <ResultCard
                title={sampleResult.sample_exam_name || "当前样卷"}
                item={normalizeSourceItem(sampleOverallSummary, "sample_exam_based", sampleOverallSummary.source_evidence || "来自上传样卷的总体识别结果。")}
              >
                <LabeledParagraph label="样卷覆盖范围" value={sampleOverallSummary.exam_component_summary} />
                <p><b>已识别部分：</b>{joinList(sampleOverallSummary.detected_sections) || "未明确"}</p>
                <p><b>缺失部分：</b>{joinList(sampleOverallSummary.missing_sections) || "未明确"}</p>
                <div>
                  <b>考前最应该关注：</b>
                  <BulletList items={sampleOverallSummary.candidate_should_focus_on} />
                </div>
              </ResultCard>
            </div>
          )}

          <div className="grid">
            <div className="plan-item">
              <h3>已识别考试部分</h3>
              {detectedSections.length > 0 ? (
                <ul className="list">
                  {detectedSections.map((section, idx) => <li key={idx}>{section}</li>)}
                </ul>
              ) : (
                <EmptyHint>当前样卷没有明确识别出考试部分。</EmptyHint>
              )}
            </div>

            <div className="plan-item needs-check">
              <h3>缺失或无法确认部分</h3>
              {missingSections.length > 0 ? (
                <ul className="list">
                  {missingSections.map((section, idx) => <li key={idx}>{section}</li>)}
                </ul>
              ) : (
                <EmptyHint>当前样卷没有报告缺失部分。</EmptyHint>
              )}
              <p className="manual-warning">如果样卷没有覆盖某一考试部分，系统不得替你编造题型或内容。</p>
            </div>
          </div>

          {sampleParts.length > 0 && (
            <div>
              <h3>样卷题型拆解</h3>
              {sampleParts.map((part, idx) => (
                <ResultCard
                  key={idx}
                  title={part.part_name || part.section || part.part || `样卷部分 ${idx + 1}`}
                  item={{
                    ...part,
                    source_type: part.source_type || "sample_exam_based",
                    source_evidence: part.source_evidence || `来自上传样卷中 ${part.part || part.section || "该"} 部分的 AI 分析结果。`
                  }}
                >
                  <p><b>考试部分：</b>{part.part || part.section || "未明确"}</p>
                  <p><b>显示名称：</b>{part.part_display_name || "未明确"}</p>
                  <p><b>题号范围：</b>{part.question_range || "未明确"}</p>
                  <p><b>页码：</b>{part.pages || part.page_range || "未明确"}</p>
                  <p><b>题量：</b>{part.question_count ? `${part.question_count} 题` : "未明确"}</p>
                  <p><b>题型：</b>{joinList(part.question_types || part.task_type || part.question_type) || "未明确"}</p>
                  <p><b>文本类型：</b>{joinList(part.text_types) || "未明确"}</p>
                  <p><b>文本数量：</b>{part.text_count || "未明确"}</p>
                  <p><b>主题领域：</b>{joinList(part.main_topics) || "未明确"}</p>
                  <p><b>考查能力：</b>{joinList(part.skills_tested || part.skill_focus || part.skill) || "未明确"}</p>
                  <p><b>难度：</b>{part.difficulty || "未明确"}</p>
                  <p><b>备考优先级：</b>{part.priority_for_training || part.priority || "未明确"}</p>

                  {formatList(part.training_suggestions).length > 0 && (
                    <>
                      <h4>训练建议</h4>
                      <ul className="list">
                        {formatList(part.training_suggestions).map((s, i) => <li key={i}>{s}</li>)}
                      </ul>
                    </>
                  )}

                  {formatList(part.key_points).length > 0 && (
                    <>
                      <h4>关键点</h4>
                      <ul className="list">
                        {formatList(part.key_points).map((p, i) => <li key={i}>{p}</li>)}
                      </ul>
                    </>
                  )}
                </ResultCard>
              ))}
            </div>
          )}

          {sampleTextBlocks.length > 0 && (
            <div>
              <h3>逐篇阅读文本精讲</h3>
              {sampleTextBlocks.map((block, idx) => (
                <ResultCard
                  key={idx}
                  title={block.text_title_or_topic || block.text_id || `文本 ${idx + 1}`}
                  item={normalizeSourceItem(block, "sample_exam_based", block.source_evidence || "来自上传样卷中阅读文本的 AI 精讲分析。")}
                >
                  <LabeledParagraph label="对应题号" value={block.related_questions} />
                  <LabeledParagraph label="页码范围" value={block.page_range} />
                  <LabeledParagraph label="文本类型" value={block.text_type} />
                  <LabeledParagraph label="主题领域" value={block.domain} />
                  <LabeledParagraph label="内容概述" value={block.main_content_summary_cn} />
                  <LabeledParagraph label="为什么是 C1 难度" value={block.why_it_is_C1_level} />
                  <LabeledParagraph label="15 天训练方法" value={block.training_method_for_15_days} />

                  {formatList(block.key_vocabulary).length > 0 && (
                    <div>
                      <h4>关键词 / 固定搭配</h4>
                      {formatList(block.key_vocabulary).map((vocab, i) => (
                        <div className="source-evidence" key={i}>
                          <p><b>{getText(vocab.word_or_phrase, `词汇 ${i + 1}`)}</b></p>
                          <LabeledParagraph label="中文含义" value={vocab.meaning_cn} />
                          <LabeledParagraph label="用法说明" value={vocab.usage_note_cn} />
                          <LabeledParagraph label="例句" value={vocab.example_from_or_based_on_text} />
                        </div>
                      ))}
                    </div>
                  )}

                  {formatList(block.key_grammar_or_discourse_features).length > 0 && (
                    <div>
                      <h4>语法 / 话语结构重点</h4>
                      {formatList(block.key_grammar_or_discourse_features).map((feature, i) => (
                        <div className="source-evidence" key={i}>
                          <p><b>{getText(feature.feature, `结构 ${i + 1}`)}</b></p>
                          <LabeledParagraph label="解释" value={feature.explanation_cn} />
                          <LabeledParagraph label="考试重要性" value={feature.why_important_for_exam} />
                        </div>
                      ))}
                    </div>
                  )}

                  {formatList(block.likely_traps).length > 0 && (
                    <div>
                      <h4>容易踩坑点</h4>
                      <BulletList items={block.likely_traps} />
                    </div>
                  )}
                </ResultCard>
              ))}
            </div>
          )}

          {sampleQuestionGroups.length > 0 && (
            <div>
              <h3>按题号段 / 题型精讲</h3>
              {sampleQuestionGroups.map((group, idx) => (
                <ResultCard
                  key={idx}
                  title={`${group.question_range || `题组 ${idx + 1}`}｜${group.task_type || "题型未明确"}`}
                  item={normalizeSourceItem(group, "sample_exam_based", group.source_evidence || "来自上传样卷题号段的 AI 分析。")}
                >
                  <LabeledParagraph label="关联文本 / 部分" value={group.related_text_or_part} />
                  <LabeledParagraph label="考查内容" value={group.what_it_tests_cn} />
                  <div>
                    <b>解题步骤：</b>
                    <BulletList items={group.how_to_solve_step_by_step_cn} />
                  </div>
                  <div>
                    <b>常见错因：</b>
                    <BulletList items={group.common_wrong_reasons_cn} />
                  </div>
                  <LabeledParagraph label="时间策略" value={group.time_strategy_cn} />
                  <LabeledParagraph label="考前必练" value={group.must_practice_before_exam_cn} />
                </ResultCard>
              ))}
            </div>
          )}

          {sampleQuestionByQuestion.length > 0 && (
            <div>
              <h3>逐题分析：原题位置、原题内容、证据和讲解</h3>
              {sampleQuestionByQuestion.map((question, idx) => (
                <ResultCard
                  key={idx}
                  title={`Q${question.question_number || idx + 1}｜${question.question_type || "题型未明确"}`}
                  item={normalizeSourceItem(question, "sample_exam_based", question.source_evidence || "来自上传样卷题目文本的 AI 分析；如无官方答案，需要人工核对。")}
                >
                  <LabeledParagraph label="题号" value={question.question_number} />
                  <LabeledParagraph label="题型" value={question.question_type} />
                  <LabeledParagraph label="对应文章 / 部分" value={question.related_text_or_part} />

                  <h4>原题位置</h4>
                  <LabeledParagraph label="页码" value={question.question_location?.page || question.page || question.page_number} />
                  <LabeledParagraph label="行号范围" value={
                    question.question_location
                      ? `${question.question_location.line_start || "?"}–${question.question_location.line_end || "?"}`
                      : question.line_range
                  } />
                  <LabeledParagraph label="位置原文" value={question.question_location?.raw_location_text} />

                  <h4>原题内容</h4>
                  <LabeledParagraph label="题干 / 任务要求" value={question.original_question_text || question.question_stem_or_prompt} />

                  {formatList(question.original_options || question.options_detected).length > 0 && (
                    <div>
                      <b>选项：</b>
                      <ul className="list">
                        {formatList(question.original_options || question.options_detected).map((opt, i) => (
                          <li key={i}>
                            {typeof opt === "object"
                              ? `${opt.label || String.fromCharCode(65 + i)}. ${opt.text || ""}`
                              : opt}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  <h4>原文证据位置</h4>
                  <LabeledParagraph label="对应文本" value={question.related_reading_text?.text_id} />
                  <LabeledParagraph label="证据页码" value={question.related_reading_text?.page} />
                  <LabeledParagraph label="证据行号 / 段落" value={question.related_reading_text?.paragraph_or_line_range} />
                  <LabeledParagraph label="原文证据摘录" value={question.related_reading_text?.evidence_excerpt || question.evidence_in_text} />

                  <h4>题目讲解</h4>
                  <LabeledParagraph label="考查能力" value={question.tested_skill} />
                  <LabeledParagraph label="难度估计" value={question.difficulty_estimate} />
                  <LabeledParagraph label="题目分析" value={question.analysis_cn} />
                  <LabeledParagraph label="解题方法" value={question.how_to_solve_cn} />
                  <LabeledParagraph label="答案 / 推断" value={question.answer_or_inference} />
                  <LabeledParagraph label="其他选项为什么可能错" value={question.why_other_options_may_be_wrong_cn} />
                  <LabeledParagraph label="词汇 / 语法重点" value={question.vocabulary_or_grammar_focus} />
                  <LabeledParagraph label="易错点" value={question.candidate_trap_cn} />
                  <LabeledParagraph label="复盘方法" value={question.review_method_cn} />
                  {question.why_manual_check && <LabeledParagraph label="核对原因" value={question.why_manual_check} />}
                </ResultCard>
              ))}
            </div>
          )}

          {highFrequencyTypes.length > 0 && (
            <div>
              <h3>样卷暴露出的高频题型 / 高频能力</h3>
              {highFrequencyTypes.map((item, idx) => (
                <ResultCard
                  key={idx}
                  title={`${item.section || "样卷"}｜${item.task_type || item.name || `高频项 ${idx + 1}`}`}
                  item={{
                    ...item,
                    source_type: item.source_type || "sample_exam_based",
                    source_evidence: item.source_evidence || "来自上传样卷的高频题型分析。"
                  }}
                >
                  <p><b>训练建议：</b>{item.training_suggestion || item.suggestion || item.method || "暂无"}</p>
                </ResultCard>
              ))}
            </div>
          )}

          {formatList(sampleResult?.most_important_focus_points).length > 0 && (
            <div>
              <h3>样卷显示出的最重要备考重点</h3>
              {formatList(sampleResult.most_important_focus_points).map((point, idx) => {
                const pointObj = typeof point === "object" ? point : { focus_point: point };
                return (
                  <ResultCard
                    key={idx}
                    title={pointObj.focus_point || `重点 ${idx + 1}`}
                    item={normalizeSourceItem(pointObj, "sample_exam_based", pointObj.sample_exam_evidence || "来自上传样卷的综合考点分析。")}
                  >
                    <LabeledParagraph label="为什么重要" value={pointObj.why_important_cn} />
                    <LabeledParagraph label="样卷证据" value={pointObj.sample_exam_evidence} />
                    <LabeledParagraph label="15 天训练方法" value={pointObj.how_to_train_in_15_days} />
                    <LabeledParagraph label="优先级" value={pointObj.priority} />
                    {!pointObj.why_important_cn && <p>{getText(pointObj.focus_point)}</p>}
                  </ResultCard>
                );
              })}
            </div>
          )}

          {formatList(sampleResult?.risk_points_for_candidate).length > 0 && (
            <div>
              <h3>考生高风险失分点</h3>
              {formatList(sampleResult.risk_points_for_candidate).map((risk, idx) => {
                const riskObj = typeof risk === "object" ? risk : { risk_point: risk };
                return (
                  <ResultCard
                    key={idx}
                    title={riskObj.risk_point || `风险点 ${idx + 1}`}
                    item={normalizeSourceItem(riskObj, "sample_exam_based", riskObj.example_from_sample || "来自上传样卷的风险点分析。")}
                  >
                    <LabeledParagraph label="样卷例子" value={riskObj.example_from_sample} />
                    <LabeledParagraph label="为什么容易失分" value={riskObj.why_students_lose_points} />
                    <LabeledParagraph label="避免方法" value={riskObj.how_to_avoid_it} />
                    <LabeledParagraph label="优先级" value={riskObj.priority} />
                    {!riskObj.why_students_lose_points && <p>{getText(riskObj.risk_point)}</p>}
                  </ResultCard>
                );
              })}
            </div>
          )}

          {sampleFifteenDayStrategy.length > 0 && (
            <div>
              <h3>基于这份样卷的 15 天使用方案</h3>
              {sampleFifteenDayStrategy.map((item, idx) => (
                <ResultCard
                  key={idx}
                  title={item.day_range || `阶段 ${idx + 1}`}
                  item={normalizeSourceItem(item, "sample_exam_based", "来自上传样卷的 15 天备考策略分析。")}
                >
                  <LabeledParagraph label="训练重点" value={item.training_focus} />
                  <LabeledParagraph label="如何使用这份样卷" value={item.what_to_do_with_this_sample_exam} />
                  <LabeledParagraph label="预期产出" value={item.expected_output} />
                </ResultCard>
              ))}
            </div>
          )}

          {sampleMissingOrUncertainItems.length > 0 && (
            <div>
              <h3>样卷中需要人工核对的内容</h3>
              {sampleMissingOrUncertainItems.map((item, idx) => (
                <ResultCard
                  key={idx}
                  title={item.item || `核对项 ${idx + 1}`}
                  item={{ ...item, manual_check_required: true, source_type: "sample_exam_based" }}
                >
                  <LabeledParagraph label="原因" value={item.reason} />
                  <LabeledParagraph label="建议核对" value={item.suggested_manual_check} />
                </ResultCard>
              ))}
            </div>
          )}
        </SectionCard>
      )}

      {focusResult && (
        <SectionCard title="综合考试重点：教材 + 样卷共同指向什么">
          {focusPoints.length === 0 && <EmptyHint>当前考试重点结果为空。请查看原始 JSON。</EmptyHint>}
          {focusPoints.map((f, idx) => (
            <ResultCard key={idx} title={`${f.skill || "能力"}｜${f.focus_point || f.name || `重点 ${idx + 1}`}`} item={f}>
              <p><b>优先级：</b>{f.priority || "未明确"}</p>
              <LabeledParagraph label="为什么重要" value={f.why_important_cn || f.reason_cn || f.why_important} />
              <LabeledParagraph label="教材依据" value={f.evidence_from_textbook || f.textbook_evidence} />
              <LabeledParagraph label="样卷依据" value={f.evidence_from_sample_exam || f.sample_exam_evidence} />
              <LabeledParagraph label="训练方法" value={f.training_method || f.method} />
              <LabeledParagraph label="具体练习步骤" value={f.practice_steps_cn || f.practice_steps} />
              <LabeledParagraph label="推荐天数" value={f.recommended_days} />
              <LabeledParagraph label="常见失分点" value={f.risk || f.risk_points_cn || f.common_mistakes_cn} />
              <LabeledParagraph label="达标标准" value={f.success_criteria_cn || f.checklist_cn} />
            </ResultCard>
          ))}

          {mustPracticeTasks.length > 0 && (
            <div>
              <h3>必须练习的任务</h3>
              {mustPracticeTasks.map((task, idx) => (
                <ResultCard key={idx} title={task.task || task.name || `任务 ${idx + 1}`} item={task}>
                  <LabeledParagraph label="原因" value={task.reason || task.reason_cn} />
                  <LabeledParagraph label="练法" value={task.practice_method || task.method || task.how_to_practice_cn} />
                  <LabeledParagraph label="材料位置" value={task.pages || task.location || task.source_evidence} />
                  <LabeledParagraph label="预期产出" value={task.expected_output || task.expected_output_cn} />
                  <LabeledParagraph label="检查标准" value={task.checklist || task.success_criteria_cn} />
                </ResultCard>
              ))}
            </div>
          )}
        </SectionCard>
      )}

      {planResult && (
        <SectionCard title="15 天计划预览">
          {planDays.length === 0 && <EmptyHint>当前计划结果为空。请查看原始 JSON。</EmptyHint>}
          {planDays.map(day => (
            <div className="plan-item" key={day.day}>
              <h3>Day {day.day}: {day.title}</h3>
              <p><b>页码：</b>{day.pages}</p>
              <p><b>考试部分：</b>{day.exam_part}</p>
              <p><b>目标：</b>{day.goal}</p>
              <p><b>预计用时：</b>{day.estimated_time_minutes} 分钟</p>

              {formatList(day.tasks).length > 0 && (
                <div>
                  <h4>教材 / 样卷任务</h4>
                  {formatList(day.tasks).map((task, idx) => (
                    <ResultCard key={idx} title={task.task || task.item || `任务 ${idx + 1}`} item={task}>
                      <LabeledParagraph label="任务" value={task.task || task.item} />
                      <LabeledParagraph label="来源说明" value={task.source_evidence || task.evidence} />
                    </ResultCard>
                  ))}
                </div>
              )}

              {formatList(day.ai_tasks).length > 0 && (
                <div>
                  <h4>AI 扩展练习</h4>
                  {formatList(day.ai_tasks).map((task, idx) => (
                    <ResultCard key={idx} title={task.task || task.item || `AI练习 ${idx + 1}`} item={task}>
                      <LabeledParagraph label="任务" value={task.task || task.item} />
                      <LabeledParagraph label="来源说明" value={task.source_evidence || task.evidence} />
                    </ResultCard>
                  ))}
                </div>
              )}

              {formatList(day.checklist).length > 0 && (
                <div>
                  <h4>完成检查清单</h4>
                  {formatList(day.checklist).map((item, idx) => (
                    <ResultCard key={idx} title={item.item || `检查项 ${idx + 1}`} item={item}>
                      <LabeledParagraph label="检查项" value={item.item} />
                      <LabeledParagraph label="来源说明" value={item.source_evidence || item.evidence} />
                    </ResultCard>
                  ))}
                </div>
              )}

              <LabeledParagraph label="输出要求" value={day.output_requirement} />
            </div>
          ))}
        </SectionCard>
      )}
    </div>
  );
}
