import React, { FormEvent, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { Cloud, Folder, Clock3, Star, Trash2, Users, HardDrive, Search, Upload, Plus, ShieldCheck, LogOut, LockKeyhole } from "lucide-react";
import "./style.css";

type User = { id: number; email: string; display_name: string; role: "admin" | "member" };
const API = "/api/v1";

function Login({ onLogin }: { onLogin: (token: string, user: User) => void }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function submit(event: FormEvent) {
    event.preventDefault(); setBusy(true); setError("");
    try {
      const response = await fetch(`${API}/auth/login`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, password }) });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Không thể đăng nhập");
      onLogin(data.access_token, data.user);
    } catch (err) { setError(err instanceof Error ? err.message : "Lỗi kết nối máy chủ"); }
    finally { setBusy(false); }
  }
  return <div className="loginpage"><form className="loginbox" onSubmit={submit}>
    <div className="loginbrand"><div className="brandmark"><Cloud size={27}/></div><div><b>DG DRIVE</b><small>PRIVATE CLOUD</small></div></div>
    <h1>Đăng nhập</h1><p className="muted">Truy cập không gian lưu trữ nội bộ DG Automation.</p>
    <label>Email</label><input type="email" autoComplete="username" required value={email} onChange={e=>setEmail(e.target.value)} placeholder="admin@company.com"/>
    <label>Mật khẩu</label><input type="password" autoComplete="current-password" required value={password} onChange={e=>setPassword(e.target.value)} placeholder="Nhập mật khẩu"/>
    {error && <div className="loginerror">{error}</div>}
    <button className="loginbutton" disabled={busy}>{busy ? "Đang xác thực..." : <><LockKeyhole size={16}/> Đăng nhập hệ thống</>}</button>
    <small className="loginhint">Tài khoản được cấp bởi quản trị viên hệ thống.</small>
  </form></div>;
}

function App() {
  const [token, setToken] = useState(() => localStorage.getItem("dgdrive_token") || "");
  const [user, setUser] = useState<User | null>(null);
  const [checking, setChecking] = useState(true);
  const folders = ["Tài liệu", "Bản vẽ CAD", "Chương trình PLC"];
  useEffect(() => {
    if (!token) { setChecking(false); return; }
    fetch(`${API}/auth/me`, { headers: { Authorization: `Bearer ${token}` } })
      .then(async r => { if (!r.ok) throw new Error("expired"); return r.json(); })
      .then(setUser)
      .catch(() => { localStorage.removeItem("dgdrive_token"); setToken(""); setUser(null); })
      .finally(() => setChecking(false));
  }, [token]);
  function login(nextToken: string, nextUser: User) { localStorage.setItem("dgdrive_token", nextToken); setToken(nextToken); setUser(nextUser); }
  function logout() { localStorage.removeItem("dgdrive_token"); setToken(""); setUser(null); }
  if (checking) return <div className="loading">DG DRIVE · Đang kiểm tra phiên đăng nhập...</div>;
  if (!token || !user) return <Login onLogin={login}/>;
  return <div className="shell">
    <aside className="sidebar">
      <div className="brand"><div className="brandmark"><Cloud size={25}/></div><div><b>DG DRIVE</b><small>PRIVATE CLOUD</small></div></div>
      <button className="newbtn" disabled><Plus size={17}/> Tạo mới <small>GĐ 3</small></button>
      <nav><a className="active"><HardDrive/> My Drive</a><a><Users/> Được chia sẻ</a><a><Clock3/> Gần đây</a><a><Star/> Đánh dấu sao</a><a><Trash2/> Thùng rác</a></nav>
      <div className="storage"><div className="storage-title"><span>Dung lượng</span><span>0%</span></div><div className="bar"></div><small>Chưa cấu hình hạn mức</small></div>
      <div className="sidefoot"><ShieldCheck size={15}/> Lưu trữ riêng tư</div>
    </aside>
    <main><header><div className="crumb">My Drive <span>/</span> Tổng quan</div><div className="profile"><span className="avatar">{user.display_name.slice(0,2).toUpperCase()}</span><span>{user.display_name} · {user.role === "admin" ? "Quản trị viên" : "Thành viên"}</span><button className="logout" onClick={logout} title="Đăng xuất"><LogOut size={16}/></button></div></header>
      <section className="content">
        <div className="welcome"><div><p className="eyebrow">DG AUTOMATION CLOUD</p><h1>Kho lưu trữ của bạn</h1><p className="muted">Quản lý tập trung tài liệu, bản vẽ và dữ liệu công việc.</p></div><button className="upload" disabled><Upload size={17}/> Tải tệp lên <small>Giai đoạn 3</small></button></div>
        <div className="search"><Search size={18}/>Tìm kiếm tệp và thư mục...</div>
        <div className="sectionhead"><h2>Thư mục nhanh</h2><span>Giao diện khởi tạo · Dữ liệu mẫu</span></div>
        <div className="folders">{folders.map(name=><div className="folder" key={name}><div className="foldericon"><Folder size={21}/></div><div><b>{name}</b><small>Thư mục mẫu</small></div><span className="dots">···</span></div>)}</div>
        <div className="sectionhead fileshead"><h2>Tệp gần đây</h2><span>Chưa có dữ liệu</span></div>
        <div className="empty"><div className="emptyicon"><Cloud size={28}/></div><b>Đăng nhập thành công</b><p>Hệ thống xác thực đã hoạt động. Các chức năng thư mục và tải tệp sẽ được kết nối ở giai đoạn tiếp theo.</p></div>
        <footer>DG DRIVE <span>·</span> Phase 2 · Authentication <span>·</span> Self-hosted storage</footer>
      </section>
    </main>
  </div>;
}
createRoot(document.getElementById("root")!).render(<React.StrictMode><App/></React.StrictMode>);
