# Task 3: Khảo sát Source Code, Phân định Module & Thống kê Số lượng Unit (OWASP Juice Shop v17.1.1)

- **Trạng thái:** Hoàn thành (Đã kiểm chứng trực tiếp bằng script tự động trên mã nguồn thực)
- **Phụ trách chính:** Cả nhóm | **Tổng hợp:** TV1
- **Căn cứ mã nguồn:** Repository chính thức `https://github.com/juice-shop/juice-shop`, tag **`v17.1.1`**, commit **`39b46860612990ae18d499a20472172839fe8c77`**.
- **Công cụ kiểm chứng lặp lại:** [scripts/count_units.py](../scripts/count_units.py) và dữ liệu xuất [scripts/unit_inventory_v17.1.1.json](../scripts/unit_inventory_v17.1.1.json).

---

## 1. Tổng quan Kiến trúc Source Code & Công cụ Kiểm thử Sẵn có

Khảo sát trực tiếp cấu trúc thư mục và tệp `package.json` của **OWASP Juice Shop `v17.1.1`** cho thấy ứng dụng là hệ thống thương mại điện tử full-stack viết bằng **TypeScript**:
- **Backend:** Node.js + Express (`server.ts`, `routes/`, `lib/`, `models/`, `data/`), cơ sở dữ liệu quan hệ **SQLite** qua **Sequelize ORM** kết hợp **finale-rest** sinh tự động CRUD API (`/api/Users`, `/api/Products`, `/api/Feedbacks`, `/api/BasketItems`, ...), và cơ sở dữ liệu hướng tài liệu **MarsDB** (`data/mongodb.ts`) cho Product Reviews & Orders.
- **Frontend:** Angular SPA (`frontend/src/app/`, gồm 72 file dịch vụ/spec trong `frontend/src/app/Services/`).

### Hệ sinh thái kiểm thử có sẵn trong `package.json` (lines 50–114)

| Mức độ kiểm thử | Lệnh có sẵn (`package.json`) | Framework & Công cụ thực tế | Phạm vi đo Coverage / Thư mục test |
|---|---|---|---|
| **Backend Unit Test** | `npm run test:server` | **Mocha 8 + Chai + Sinon + Sinon-Chai + ts-node + nyc (Istanbul)** | `test/server/**/*.ts` (hiện có 27 file spec); `nyc.include`: `lib/*.ts`, `models/*.ts`, `routes/*.ts`, `server.ts` |
| **Frontend Unit Test** | `npm test` / `npm run test:chromium` | **Angular Karma + Jasmine** | `frontend/src/app/**/*.spec.ts` |
| **API / Integration Test** | `npm run test:api` (`npm run frisby`) | **Jest 26 (`ts-jest`) + Frisby + nyc** | `test/api/*Spec.[jt]s` (hiện có 50 file spec) |
| **System / E2E Test** | `npm run cypress:run` / `cypress:open` | **Cypress 13** | `test/cypress/` (hiện có 32 file spec/support) |

> **Quyết định thống nhất kỹ thuật (tương thích 100% dự án gốc):**
> Nhóm thống nhất sử dụng **Mocha + Chai + Sinon + nyc** cho **Unit Testing** (tương thích trực tiếp `npm run test:server` và tự động xuất báo cáo branch coverage C2 qua `nyc`), **Jest + Frisby** (hoặc Mocha/Supertest tương đương) cho **Integration/API Testing**, và **Cypress** (kèm kịch bản hệ thống chuẩn) cho **System Testing**.

---

## 2. Định nghĩa Thống nhất về "Unit" & Phạm vi Thống kê

Để tránh tình trạng mỗi thành viên đếm theo một tiêu chuẩn khác nhau, nhóm căn cứ trực tiếp vào cấu hình đo độ phủ chính thức của dự án tại `package.json` (`"nyc.include"`, dòng 101–114):

```json
"nyc": {
  "extends": "@istanbuljs/nyc-config-typescript",
  "all": true,
  "include": ["lib/*.ts", "models/*.ts", "routes/*.ts", "server.ts"]
}
```

### Quy ước định nghĩa 1 Unit (Exported Callable Unit)
Một **Unit** trong phạm vi kiểm thử đơn vị backend được định nghĩa là **mỗi hàm / route handler factory / middleware factory / Express router handler / phương thức xuất khẩu (exported callable function/method)** có thể được `require`/`import` và gọi kiểm thử độc lập trong Mocha/Sinon.
- **Không** tính các hằng số dữ liệu thuần (`roles`, `redirectAllowlist`, `SNIPPET_PATHS`), khai báo `interface`/`type` (`lib/config.types.ts`), hay instance cấu hình (`lib/logger.ts`, `models/index.ts`).
- Các **hàm phụ nội bộ không export** (internal helpers, ví dụ `quantityCheck()` trong `routes/basketItems.ts` hay `calculateApplicableDiscount()` trong `routes/order.ts`) và các **Sequelize attribute setter/hook** trong `models/*.ts` được thống kê ở cột riêng để minh bạch hoàn toàn, và được kiểm thử gián tiếp thông qua unit xuất khẩu gọi chúng.

---

## 3. Thống kê Tổng thể Source Code Backend (`v17.1.1`)

Kết quả quét tự động bằng [scripts/count_units.py](../scripts/count_units.py) (đã rà soát thủ công từng file để đảm bảo 0 lỗi bỏ sót / 0 đếm trùng):

| Thành phần thư mục | Thuộc `nyc.include`? | Số file `.ts` | Số Unit xuất khẩu | Setter / Hook Model | Hàm helper nội bộ | Ghi chú kiểm chứng |
|---|---:|---:|---:|---:|---:|---|
| **`routes/*.ts`** (Tầng Route / Controller) | Có | **61** | **112** | 0 | 27 | Toàn bộ HTTP route handlers & middleware nghiệp vụ |
| **`lib/*.ts`** (Thư viện lõi & bảo mật) | Có | **14** | **82** | 0 | 14 | Gồm `insecurity.ts` (27), `utils.ts` (24), `challengeUtils.ts` (9), `accuracy.ts` (7), `antiCheat.ts` (5), ... (`config.types.ts` & `logger.ts` có 0 hàm) |
| **`models/*.ts`** (Sequelize Models) | Có | **21** | **20** | 9 | 0 | 20 hàm `*ModelInit` + 9 setter/hook (`user.ts` có 5, `feedback.ts` có 2, `product.ts` có 1, `securityAnswer.ts` có 1) |
| **`server.ts`** (Khởi tạo Express & routing) | Có | **1** | **2** | 0 | 1 | `start()`, `close()` + đăng ký `finale-rest` và custom routes |
| **TỔNG PHẠM VI CHÍNH THỨC (`nyc.include`)** | **Có** | **97** | **216** | **9** | **42** | Tổng phạm vi đo độ phủ `npm run test:server` |
| *`lib/startup/*.ts` (tham khảo ngoài `nyc.include`)* | Không | *10* | *27* | *0* | *13* | Kiểm tra điều kiện khởi động, validate config/chatbot |
| *`frontend/src/app/Services/` (tham khảo Angular)* | Không | *72* | *—* | *—* | *—* | Angular HTTP client services + `.spec.ts` |

---

## 4. Phân định Module Chi tiết trên Toàn bộ 61 File `routes/*.ts` (MECE)

Toàn bộ **61 file (112 exported units)** trong `routes/*.ts` được phân loại rạch ròi, không trùng lặp và không bỏ sót thành **5 module nghiệp vụ thương mại điện tử cốt lõi (M1–M5)** tương ứng phân công **TV1–TV5**, và **2 nhóm hạ tầng/CTF ngoài phạm vi nghiệp vụ cốt lõi (M6–M7)**:

| Mã Module | Tên Module & Thành viên phụ trách | Danh sách file thực tế trong `routes/*.ts` | Số file | Số Unit | File đã có spec ở `test/server/` |
|---|---|---|---:|---:|---|
| **M1** | **Authentication & Account Security** *(TV1)* | `login.ts` (1), `changePassword.ts` (1), `resetPassword.ts` (1), `2fa.ts` (4), `currentUser.ts` (1), `authenticatedUsers.ts` (1), `securityQuestion.ts` (1), `saveLoginIp.ts` (1) | **8** | **11** | `currentUser.ts` (1/8) |
| **M2** | **Product Catalog, Search & Reviews** *(TV2)* | `search.ts` (1), `showProductReviews.ts` (1), `createProductReviews.ts` (1), `updateProductReviews.ts` (1), `likeProductReviews.ts` (1) | **5** | **5** | Không có (0/5) |
| **M3** | **Shopping Cart / Basket** *(TV3)* | `basket.ts` (1), `basketItems.ts` (3) | **2** | **4** | Không có (0/2) |
| **M4** | **Checkout, Coupon, Payment & Order** *(TV4)* | `coupon.ts` (1), `order.ts` (1), `orderHistory.ts` (3), `trackOrder.ts` (1), `delivery.ts` (2), `payment.ts` (3), `wallet.ts` (2), `address.ts` (3), `deluxe.ts` (2), `b2bOrder.ts` (1) | **10** | **19** | `b2bOrder.ts` (1/10) |
| **M5** | **User Profile, Feedback & Support** *(TV5)* | `userProfile.ts` (1), `updateUserProfile.ts` (1), `profileImageFileUpload.ts` (1), `profileImageUrlUpload.ts` (1), `captcha.ts` (2), `imageCaptcha.ts` (2), `dataErasure.ts` (2), `dataExport.ts` (1), `memory.ts` (2), `fileUpload.ts` (5), `recycles.ts` (2), `chatbot.ts` (3) | **12** | **23** | `fileUpload.ts` (1/12) |
| **M6** | **CTF Challenges & Security Training** *(Ngoài phạm vi cốt lõi)* | `verify.ts` (10), `continueCode.ts` (3), `restoreProgress.ts` (3), `vulnCodeSnippet.ts` (6), `vulnCodeFixes.ts` (3), `countryMapping.ts` (1), `repeatNotification.ts` (1), `easterEgg.ts` (1), `premiumReward.ts` (1), `privacyPolicyProof.ts` (1), `checkKeys.ts` (2), `nftMint.ts` (2), `web3Wallet.ts` (1) | **13** | **35** | `verify.ts`, `continueCode.ts`, `vulnCodeSnippet.ts`, `vulnCodeFixes.ts`, `countryMapping.ts`, `easterEgg.ts`, `premiumReward.ts` (7/13) |
| **M7** | **Static Serving, Config & Infra** *(Ngoài phạm vi cốt lõi)* | `angular.ts` (1), `appConfiguration.ts` (1), `appVersion.ts` (1), `languages.ts` (1), `metrics.ts` (4), `fileServer.ts` (1), `keyServer.ts` (1), `logfileServer.ts` (1), `quarantineServer.ts` (1), `redirect.ts` (1), `videoHandler.ts` (2) | **11** | **15** | `angular.ts`, `appConfiguration.ts`, `appVersion.ts`, `fileServer.ts`, `keyServer.ts`, `redirect.ts` (6/11) |
| **TỔNG** | **Toàn bộ tầng `routes/*.ts` (M1–M7)** | **61 file đầy đủ (MECE)** | **61** | **112** | **16/61 file đã có test; 45/61 file CHƯA có test** |

> **Phát hiện khoảng trống kiểm thử quan trọng (Coverage Gap):**
> Trong 37 file thuộc **5 module nghiệp vụ thương mại điện tử cốt lõi (M1–M5)**, hiện dự án gốc mới chỉ có **3/37 file** có unit test server-side (`currentUser.ts`, `b2bOrder.ts`, `fileUpload.ts`). Có tới **34/37 file nghiệp vụ cốt lõi** (gồm đăng nhập, đổi mật khẩu, tìm kiếm sản phẩm, giỏ hàng, kiểm tra tồn kho, áp dụng coupon, đặt hàng, cập nhật hồ sơ, xác thực CAPTCHA phản hồi) **chưa có unit test trong `test/server/`**.

---

## 5. Tính toán & Giải trình Tỷ lệ Lấy mẫu (~10%)

Nhóm chọn **10 unit đại diện** (2 unit/thành viên × 5 module cốt lõi M1–M5), hoàn toàn nằm trong tầng Backend Route Handlers (`routes/*.ts`) và đều thuộc nhóm **chưa có unit test sẵn**:

| Cơ sở tính mẫu (Denominator) | Tổng số Unit | Số Unit chọn | Tỷ lệ lấy mẫu thực tế | Đánh giá so với mục tiêu ~10% |
|---|---:|---:|---:|---|
| **Phạm vi chính: Toàn bộ tầng Backend Route Handlers (`routes/*.ts`, M1–M7)** | **112** | **10** | **8,93% (~9%)** | **Phù hợp sát mốc ~10%**, có ranh giới rõ ràng (100% file trong `routes/*.ts`) |
| **Phạm vi nghiệp vụ cốt lõi (5 module e-commerce M1–M5)** | **62** | **10** | **16,13%** | Vượt mốc 10% trên riêng phần nghiệp vụ người dùng cuối |
| **Toàn bộ `nyc.include` (`routes` + `lib` + `models` + `server`)** | **216** | **10** | **4,63%** | Trình bày minh bạch để giải thích vì sao nhóm tập trung mẫu vào tầng nghiệp vụ `routes/*.ts` thay vì `lib/` (nơi `insecurity.ts`, `utils.ts`, `challengeUtils.ts` đã có sẵn bộ unit test dày đặc) |

---

## 6. Ghi nhận Quan trọng về Kiến trúc `finale-rest` khi đối chiếu kế hoạch sơ bộ

Khi kiểm tra trực tiếp `server.ts` (dòng 380–561), nhóm phát hiện 3 chức năng thường thấy trên giao diện **không tồn tại dưới dạng file controller riêng trong `routes/`** mà được sinh tự động bằng thư viện `finale-rest` hoặc xử lý tại Angular frontend:
1. **Đăng ký tài khoản (`POST /api/Users`):** Không có `routes/register.ts`; được `finale-rest` sinh tự động trên `UserModel` (`server.ts#L462, L478–L493`) kèm một middleware ẩn danh trim rỗng ở `server.ts#L386–L397` và các setter/hook ở `models/user.ts`.
2. **Lọc/sắp xếp danh sách sản phẩm:** Backend `routes/search.ts#L23` cố định `ORDER BY name` theo từ khóa `q`; việc lọc bảng tức thời phía client nằm tại Angular `frontend/src/app/search-result/search-result.component.ts#L143–L164` (`filterTable()`).
3. **Gửi phản hồi khách hàng (`POST /api/Feedbacks`):** Được `finale-rest` sinh tự động trên `FeedbackModel` (`server.ts#L464`, `models/feedback.ts`), nhưng bắt buộc đi qua middleware xác thực CAPTCHA **`captchas.verifyCaptcha()`** tại `routes/captcha.ts#L36–L46` (`server.ts#L382`).

Các phát hiện thực tế này là căn cứ trực tiếp để nhóm hiệu chỉnh và chốt danh sách **10 unit có căn cứ mã nguồn 100%** ở **Task 4**.
