import { Link } from "react-router-dom";

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <h2>DAPLE C1 AI Coach</h2>
      <Link to="/">Dashboard</Link>
      <Link to="/materials">材料分析</Link>
      <Link to="/focus">考试重点</Link>
      <Link to="/plan">15天计划</Link>
      <Link to="/reading">阅读训练</Link>
      <Link to="/writing">写作批改</Link>
      <Link to="/speaking">口语模拟</Link>
      <Link to="/listening">听力训练</Link>
      <Link to="/errors">错误本</Link>
      <Link to="/progress">学习进度</Link>
    </aside>
  );
}
