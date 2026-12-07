# Hướng dẫn phối hợp GitHub, Phân quyền & Quy ước Branch/Commit (Task 1)

Tài liệu này quy định cách làm việc chung trên GitHub cho 5 thành viên (`TV1`–`TV5`) trong bài tập lớn kiểm thử **OWASP Juice Shop v17.1.1**.

---

## 1. Cấu trúc nhánh (Branching Strategy)

Nhóm áp dụng mô hình **Protected `main` + `dev` + Feature Branch theo thành viên**:

| Nhánh | Mục đích | Quyền đẩy code (`push`) |
| :--- | :--- | :--- |
| `main` | Phiên bản nộp bài chính thức (chỉ merge từ `dev` sau review cuối ngày 13/12) | **Khóa đẩy trực tiếp** (chỉ qua Pull Request, cần `TV1` approve) |
| `dev` | Nhánh tích hợp sản phẩm chung của cả 5 thành viên theo từng mốc | **Khóa đẩy trực tiếp** (merge qua Pull Request, cần ít nhất 1 người review chéo approve) |
| `feat/tv1-auth` | Nhánh làm việc của **TV1** – Module Authentication | `TV1` toàn quyền |
| `feat/tv2-product` | Nhánh làm việc của **TV2** – Module Product Management | `TV2` toàn quyền |
| `feat/tv3-cart` | Nhánh làm việc của **TV3** – Module Shopping Cart & Dependency Graph | `TV3` toàn quyền |
| `feat/tv4-checkout` | Nhánh làm việc của **TV4** – Module Checkout/Order & Tổng hợp Coverage | `TV4` toàn quyền |
| `feat/tv5-profile-feedback` | Nhánh làm việc của **TV5** – Module User Profile/Feedback & Tổng hợp Báo cáo | `TV5` toàn quyền |

*(Nếu cần tách nhỏ theo cấp độ kiểm thử, thành viên có thể tạo nhánh con: `unit/tvX-<tên-unit>`, `integ/tvX-<tên-kết-nối>`, `e2e/tvX-<tên-story>`.)*

---

## 2. Phân quyền trên GitHub Repository

Khi `TV1` tạo repository trên GitHub (ví dụ `uet-qa-juiceshop-testing`):
1. **Owner / Admin (`TV1`):** Quản trị repo, thiết lập Branch Protection Rules cho `main` và `dev`, tạo tag nộp bài.
2. **Collaborators – Write (`TV2`, `TV3`, `TV4`, `TV5`):** Đẩy code lên nhánh cá nhân, mở Pull Request và thực hiện Review chéo.
3. **Branch Protection Rules (Settings → Branches → Add rule cho `main` và `dev`):**
   - Bật **Require a pull request before merging** (`Required approvals: 1`).
   - Bật **Dismiss stale pull request approvals when new commits are pushed**.
   - Bật **Do not allow bypassing the above settings** (tùy chọn với `main`).

---

## 3. Quy ước Commit (Conventional Commits)

Mọi commit phải tuân theo mẫu:

```text
<type>(<scope>): <mô tả ngắn gọn bằng tiếng Việt hoặc tiếng Anh>
```

| `type` | Khi nào dùng | Ví dụ thực tế |
| :--- | :--- | :--- |
| `chore` | Khởi tạo repo, cài đặt môi trường, cấu hình | `chore(setup): pin OWASP Juice Shop v17.1.1 and add setup guide` |
| `docs` | Viết đặc tả, bảng ECT/BVA/DT, CFG, User Story, báo cáo | `docs(tv1-auth): add specification and CFG for login unit` |
| `test` | Thêm/sửa script Unit Test, Integration Test, Cypress E2E | `test(tv3-cart): add C2 branch coverage unit tests for basketItems` |
| `fix` | Sửa lỗi trong test script, fixture hoặc tài liệu sau review | `fix(tv4-checkout): align expected discount boundary value` |
| `refactor` | Dọn dẹp helper dùng chung, không đổi logic kiểm thử | `refactor(test): share JWT auth helper for integration suite` |

---

## 4. Quy trình mở Pull Request & Review chéo theo cặp

Cặp review chéo cố định của nhóm:
- `TV1` ⇄ `TV2` • `TV2` ⇄ `TV3` • `TV3` ⇄ `TV4` • `TV4` ⇄ `TV5` • `TV5` ⇄ `TV1`

**Quy trình 5 bước mỗi lần nộp bài phần việc:**
1. Đồng bộ nhánh mới nhất từ `dev`:
   ```bash
   git checkout dev
   git pull origin dev
   git checkout feat/tvX-<module>
   git rebase dev
   ```
2. Commit thay đổi đúng quy ước và đẩy lên nhánh cá nhân:
   ```bash
   git push -u origin feat/tvX-<module>
   ```
3. Mở **Pull Request** từ `feat/tvX-<module>` vào `dev`, điền đầy đủ `.github/pull_request_template.md`.
4. Tag đúng thành viên review chéo theo cặp.
5. Chỉ **Squash and merge** sau khi có tối thiểu **1 Approve** và không còn comment chưa xử lý.
