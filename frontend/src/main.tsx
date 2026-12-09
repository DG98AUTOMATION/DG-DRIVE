import React from "react";
import { createRoot } from "react-dom/client";
import { Cloud, Folder, Clock3, Star, Trash2, Users, HardDrive, Search, Upload, Plus, ShieldCheck } from "lucide-react";
import "./style.css";

function App() {
  const folders = ["Tài liệu", "Bản vẽ CAD", "Chương trình PLC"];
  return <div className="shell">
    <aside className="sidebar">
      <div className="brand"><div className="brandmark"><Cloud size={25}/></div><div><b>DG DRIVE</b><small>PRIVATE CLOUD</small></div></div>
      <button className="newbtn" disabled><Plus size={17}/> Tạo mới <small>GĐ 3</small></button>
      <nav>
        <a className="active"><HardDrive/> My Drive</a><a><Users/> Được chia sẻ</a><a><Clock3/> Gần đây</a><a><Star/> Đánh dấu sao</a><a><Trash2/> Thùng rác</a>
      </nav>
      <div className="storage"><div className="storage-title"><span>Dung lượng</span><span>0%</span></div><div className="bar"></div><small>Chưa cấu hình hạn mức</small></div>
      <div className="sidefoot"><ShieldCheck size={15}/> Lưu trữ riêng tư</div>
    </aside>
    <main><header><div className="crumb">My Drive <span>/</span> Tổng quan</div><div className="profile"><span className="avatar">DG</span><span>Quản trị viên</span></div></header>
      <section className="content">
        <div className="welcome"><div><p className="eyebrow">DG AUTOMATION CLOUD</p><h1>Kho lưu trữ của bạn</h1><p className="muted">Quản lý tập trung tài liệu, bản vẽ và dữ liệu công việc.</p></div><button className="upload" disabled><Upload size={17}/> Tải tệp lên <small>Giai đoạn 3</small></button></div>
        <div className="search"><Search size={18}/>Tìm kiếm tệp và thư mục...</div>
        <div className="sectionhead"><h2>Thư mục nhanh</h2><span>Giao diện khởi tạo · Dữ liệu mẫu</span></div>
        <div className="folders">{folders.map(name=><div className="folder" key={name}><div className="foldericon"><Folder size={21}/></div><div><b>{name}</b><small>Thư mục mẫu</small></div><span className="dots">···</span></div>)}</div>
        <div className="sectionhead fileshead"><h2>Tệp gần đây</h2><span>Chưa có dữ liệu</span></div>
        <div className="empty"><div className="emptyicon"><Cloud size={28}/></div><b>Không gian lưu trữ đã sẵn sàng</b><p>Kết nối API và hoàn thiện đăng nhập, upload ở các giai đoạn tiếp theo.</p></div>
        <footer>DG DRIVE <span>·</span> Phase 1 scaffold <span>·</span> Self-hosted storage</footer>
      </section>
    </main>
  </div>;
}
createRoot(document.getElementById("root")!).render(<React.StrictMode><App/></React.StrictMode>);
