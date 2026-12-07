# Task 4: Danh sách 10 Unit Mẫu Được Chốt (Có Căn cứ Source Code Thực tế)

- **Trạng thái:** Hoàn thành (100% đối chiếu trực tiếp trên `OWASP Juice Shop v17.1.1`, commit `39b46860612990ae18d499a20472172839fe8c77`)
- **Phụ trách chính:** TV1 | **Phối hợp:** Cả nhóm (TV1–TV5)
- **Tỷ lệ lấy mẫu:** **10 / 112 unit** thuộc tầng Backend Route Handlers `routes/*.ts` (**8,93% ≈ 9%**), tương đương **10 / 62 unit** (**16,13%**) của 5 module nghiệp vụ thương mại điện tử cốt lõi (M1–M5).

---

## 1. Tiêu chí Tuyển chọn 10 Unit Mẫu

Mỗi unit trong danh sách đều phải đáp ứng đồng thời 5 tiêu chí kỹ thuật sau:
1. **Tồn tại thực trong mã nguồn `v17.1.1`:** Xác định chính xác đường dẫn file, tên hàm xuất khẩu, dải dòng code (`#L..`) và endpoint HTTP gắn trong `server.ts`.
2. **Chưa có unit test server-side sẵn:** Cả 10 unit đều nằm trong 45/61 file `routes/*.ts` chưa có spec trong `test/server/`, giúp bài làm mang giá trị tăng coverage thực tế khi chạy `npm run test:server` (`nyc`).
3. **Giàu logic rẽ nhánh (Decision Branches):** Mỗi unit có từ **4 đến 14 nhánh quyết định** (điều kiện `if/else`, kiểm tra biên, lỗi Promise `.catch`), đảm bảo đủ chiều sâu để thiết kế **ECT, BVA, Decision Table (Task 6)**, vẽ **CFG** và đo **C2 Branch Coverage (Task 7–9)**.
4. **Khả năng cô lập (Mock/Stub) tốt với Sinon:** Cho phép stub trực tiếp Sequelize Models (`UserModel`, `BasketModel`, `BasketItemModel`, `QuantityModel`, `DeliveryModel`, `WalletModel`, `CaptchaModel`), MarsDB (`reviewsCollection`, `ordersCollection`) và `lib/insecurity` để chạy nhanh, không phụ thuộc DB thật.
5. **Đồng bộ liền mạch sang Integration & System Testing (Task 10–16):** Trải đều đúng 5 module cốt lõi `TV1–TV5`, hỗ trợ xây dựng Dependency Graph, 10–15 bộ Integration Test và 15 User Story / Scenario Cypress đầu-cuối (đăng nhập → tìm sản phẩm → thêm giỏ → áp mã & đặt hàng → cập nhật hồ sơ & gửi đánh giá).

---

## 2. Bảng Tổng hợp 10 Unit Mẫu Chính thức (TV1–TV5)

| Mã Unit | Thành viên | Module | File Source Code (`v17.1.1`) | Tên Hàm / Unit xuất khẩu | Dải dòng | Endpoint HTTP (`server.ts`) | Số nhánh ước tính (C2) | Chênh lệch so với kế hoạch sơ bộ (nếu có) |
|---|---|---|---|---|---|---|---:|---|
| **U01** | **TV1** | M1 – Authentication | `routes/login.ts` | `login()` *(kèm `afterLogin`)* | `L20–L85` | `POST /rest/user/login` (`server.ts#L564`) | ~7 nhánh | Khớp 100% ("đăng nhập") |
| **U02** | **TV1** | M1 – Authentication | `routes/changePassword.ts` | `changePassword()` | `L14–L49` | `GET /rest/user/change-password` (`server.ts#L565`) | ~7 nhánh | **Điều chỉnh có căn cứ:** `POST /api/Users` sinh bởi `finale-rest` (không có `routes/register.ts`), nên chọn `changePassword()` kiểm thử logic xác thực mật khẩu & token; luồng đăng ký được kiểm thử ở Integration/System Test |
| **U03** | **TV2** | M2 – Product Management | `routes/search.ts` | `searchProducts()` | `L19–L73` | `GET /rest/products/search` (`server.ts#L570`) | ~8 nhánh | Khớp 100% ("tìm kiếm sản phẩm", có biên cắt chuỗi 200 ký tự) |
| **U04** | **TV2** | M2 – Product Management | `routes/showProductReviews.ts` | `productReviews()` *(Show Reviews)* | `L28–L47` | `GET /rest/products/:id/reviews` (`server.ts#L603`) | ~5 nhánh | **Điều chỉnh có căn cứ:** Backend `search.ts` cố định `ORDER BY name`, lọc bảng nằm ở Angular `SearchResultComponent.filterTable()`; chọn `showProductReviews.ts` để giữ trọn bộ 10 unit đồng nhất ở backend `routes/*.ts` (Mocha+nyc) |
| **U05** | **TV3** | M3 – Shopping Cart | `routes/basketItems.ts` | `addBasketItem()` | `L19–L55` | `POST /api/BasketItems` (`server.ts#L405`) | ~6 nhánh | Khớp 100% ("thêm vào giỏ hàng") |
| **U06** | **TV3** | M3 – Shopping Cart | `routes/basketItems.ts` | `quantityCheckBeforeBasketItemUpdate()` *(gọi `quantityCheck`)* | `L65–L100` | `PUT /api/BasketItems/:id` (`server.ts#L404`) | ~7 nhánh | Khớp 100% ("cập nhật số lượng", kiểm tra tồn kho, giới hạn `limitPerUser` và ngoại lệ Deluxe) |
| **U07** | **TV4** | M4 – Checkout / Order | `routes/coupon.ts` | `applyCoupon()` | `L11–L35` | `PUT /rest/basket/:id/coupon/:coupon` (`server.ts#L573`) | ~6 nhánh | Khớp nghiệp vụ tính chiết khấu trước khi tính tổng đơn |
| **U08** | **TV4** | M4 – Checkout / Order | `routes/order.ts` | `placeOrder()` *(gọi `calculateApplicableDiscount`)* | `L33–L195` | `POST /rest/basket/:id/checkout` (`server.ts#L572`) | ~14 nhánh | Khớp 100% ("tính tổng đơn & tạo đơn hàng") |
| **U09** | **TV5** | M5 – User Profile / Feedback | `routes/updateUserProfile.ts` | `updateUserProfile()` | `L15–L44` | `POST /profile` (`server.ts#L635`) | ~5 nhánh | Khớp 100% ("cập nhật hồ sơ") |
| **U10** | **TV5** | M5 – User Profile / Feedback | `routes/captcha.ts` | `captchas.verifyCaptcha()` | `L36–L46` | Middleware cho `POST /api/Feedbacks` (`server.ts#L382`) | ~4 nhánh | **Điều chỉnh có căn cứ:** Lưu bản ghi `POST /api/Feedbacks` do `finale-rest` sinh tự động, còn `captchas.verifyCaptcha()` là cổng nghiệp vụ bắt buộc chặn gửi đánh giá sai CAPTCHA |

---

## 3. Hồ sơ Kỹ thuật Chi tiết từng Unit (Phục vụ trực tiếp Task 5–9)

### TV1 – Module M1: Authentication & Account Security

#### **U01 – `login()` (`routes/login.ts`, dòng 20–85)**
- **Endpoint:** `POST /rest/user/login` (`server.ts#L564`)
- **Đầu vào:** `req.body.email`, `req.body.password`
- **Đầu ra:**
  - `200 OK` `{ authentication: { token, bid, umail } }` nếu xác thực hợp lệ và không bật 2FA.
  - `401 Unauthorized` `{ status: 'totp_token_required', data: { tmpToken } }` nếu tài khoản có `totpSecret !== ''`.
  - `401 Unauthorized` `'Invalid email or password.'` nếu không khớp tài khoản.
  - `next(error)` nếu truy vấn SQL hoặc `BasketModel.findOrCreate` phát sinh lỗi.
- **Các điểm rẽ nhánh chính (CFG / C2):**
  1. Giá trị mặc định `req.body.email || ''` và `req.body.password || ''` (`L36`).
  2. `user.data?.id && user.data.totpSecret !== ''` (`L39`) → nhánh yêu cầu 2FA.
  3. `else if (user.data?.id)` (`L49`) → gọi `afterLogin()` → `BasketModel.findOrCreate()` thành công (`L24`) hoặc `.catch(next)` (`L29`).
  4. `else` (`L52`) → trả `401 Invalid email or password`.
  5. `.catch((error) => next(error))` (`L55`) khi truy vấn DB lỗi.
- **Phụ thuộc cần Stub/Mock (Unit Test) & Tích hợp (Integration Test):** `models.sequelize.query`, `BasketModel.findOrCreate`, `security.hash`, `security.authorize`, `security.authenticatedUsers.put`, `challengeUtils.solveIf`.
- **Gợi ý kỹ thuật thiết kế test (Task 5):** Decision Table với 3 điều kiện `(tài khoản hợp lệ?, totpSecret khác rỗng?, DB hoạt động?)`; ECT cho email/password rỗng, sai định dạng, hợp lệ, có/không có 2FA.

#### **U02 – `changePassword()` (`routes/changePassword.ts`, dòng 14–49)**
- **Endpoint:** `GET /rest/user/change-password?current=...&new=...&repeat=...` (`server.ts#L565`)
- **Đầu vào:** `req.query.current`, `req.query.new`, `req.query.repeat`, `req.headers.authorization`, `req.connection.remoteAddress`
- **Đầu ra:**
  - `401` `'Password cannot be empty.'` nếu `new` rỗng hoặc `'undefined'`.
  - `401` `'New and repeated password do not match.'` nếu `new !== repeat`.
  - `next(Error 'Blocked illegal activity...')` nếu thiếu/sai token phiên đăng nhập.
  - `401` `'Current password is not correct.'` nếu truyền `current` nhưng hash không khớp mật khẩu hiện tại.
  - `200 OK` `{ user }` nếu cập nhật thành công; `next(error)` nếu `findByPk` hoặc `update` lỗi.
- **Các điểm rẽ nhánh chính (CFG / C2):** `L20` (`!newPassword || newPassword === 'undefined'`), `L22` (`newPassword !== repeatPassword`), `L25` (`headers.authorization ? ... : null`), `L27` (`if (loggedInUser)`), `L28` (`currentPassword && hash !== stored`), `L32` (`user != null`), `L36` & `L40` (`.catch(next)`).
- **Phụ thuộc cần Stub/Mock:** `security.authenticatedUsers.get`, `security.hash`, `UserModel.findByPk`, `user.update`, `challengeUtils.solveIf`.
- **Gợi ý kỹ thuật thiết kế test (Task 5):** Decision Table 4 điều kiện (`new hợp lệ`, `new === repeat`, `token hợp lệ`, `current trống/đúng/sai`) — đặc biệt phát hiện hành vi thực tế của Juice Shop khi `current` bị bỏ trống (`!currentPassword` vẫn cho đổi mật khẩu, liên quan challenge Bender!).

---

### TV2 – Module M2: Product Catalog, Search & Reviews

#### **U03 – `searchProducts()` (`routes/search.ts`, dòng 19–73)**
- **Endpoint:** `GET /rest/products/search?q=<criteria>` (`server.ts#L570`)
- **Đầu vào:** `req.query.q` (chuỗi tìm kiếm, có thể `undefined`, chuỗi `'undefined'`, rỗng, hoặc dài > 200 ký tự).
- **Đầu ra:** `200 OK` `{ status: 'success', data: Product[] }` (đã dịch `name` và `description` qua `req.__()`) hoặc `next(error.parent)` khi SQL lỗi.
- **Các điểm rẽ nhánh chính (CFG / C2):**
  1. `req.query.q === 'undefined' ? '' : req.query.q ?? ''` (`L21`) — phân biệt 3 trường hợp: `'undefined'`, `undefined`/`null`, chuỗi hợp lệ.
  2. `(criteria.length <= 200) ? criteria : criteria.substring(0, 200)` (`L22`) — **biên cứng BVA cực rõ: 0, 1, 199, 200, 201, 250 ký tự**.
  3. Kiểm tra `challengeUtils.notSolved(...)` (`L26`, `L45`).
  4. Vòng lặp `for (let i = 0; i < products.length; i++)` (`L64`) — 0 sản phẩm (mảng rỗng) vs ≥ 1 sản phẩm.
  5. `.catch((error) => next(error.parent))` (`L69`).
- **Phụ thuộc cần Stub/Mock:** `models.sequelize.query`, `UserModel.findAll`, `challengeUtils.notSolved`, `req.__`.

#### **U04 – `productReviews()` / Show Product Reviews (`routes/showProductReviews.ts`, dòng 28–47)**
- **Endpoint:** `GET /rest/products/:id/reviews` (`server.ts#L603`)
- **Đầu vào:** `req.params.id`, header JWT (nếu đã đăng nhập).
- **Đầu ra:** `200 OK` `{ status: 'success', data: Review[] }` (gắn `liked: true` nếu khách chưa đăng nhập hoặc email nằm trong `likedBy`) hoặc `400 Bad Request` `{ error: 'Wrong Params' }` khi truy vấn MarsDB lỗi.
- **Các điểm rẽ nhánh chính (CFG / C2):**
  1. `!utils.isChallengeEnabled(challenges.noSqlCommandChallenge) ? Number(req.params.id) : req.params.id` (`L30`).
  2. Promise resolve (`L34`) vs reject → `400 { error: 'Wrong Params' }` (`L44`).
  3. Vòng lặp `for (let i = 0; i < reviews.length; i++)` (`L38`) — 0 review vs nhiều review.
  4. `user === undefined || reviews[i].likedBy.includes(user.data.email)` (`L39`) → nhánh `liked = true` vs giữ nguyên chưa like.
- **Phụ thuộc cần Stub/Mock:** `db.reviewsCollection.find`, `security.authenticatedUsers.from`, `utils.isChallengeEnabled`, `challengeUtils.solveIf`.

---

### TV3 – Module M3: Shopping Cart (Basket)

#### **U05 – `addBasketItem()` (`routes/basketItems.ts`, dòng 19–55)**
- **Endpoint:** `POST /api/BasketItems` (`server.ts#L405`, chạy sau `appendUserId` và `quantityCheckBeforeBasketItemAddition`)
- **Đầu vào:** `req.rawBody` (chuỗi JSON thô chứa `ProductId`, `BasketId`, `quantity`), thông tin `user` từ `security.authenticatedUsers.from(req)`.
- **Đầu ra:**
  - `401 Unauthorized` `"{'error' : 'Invalid BasketId'}"` nếu `user` tồn tại, `basketIds[0]` khác rỗng/`'undefined'` và `Number(user.bid) != Number(basketIds[0])`.
  - `200 OK` `{ status: 'success', data: addedBasketItem }` nếu lưu `BasketItemModel` thành công.
  - `next(error)` nếu `save()` thất bại.
- **Các điểm rẽ nhánh chính (CFG / C2):**
  1. Vòng lặp `for` duyệt mảng `utils.parseJsonCustom(req.rawBody)` với 3 nhánh `if / else if` (`ProductId`, `BasketId`, `quantity`) và key lạ (`L26–L34`).
  2. Điều kiện phân quyền giỏ hàng `L37` → nhánh `401` vs nhánh tạo & lưu item (`L39–L53`).
  3. `basketItemInstance.save()` resolve (`L48`) vs `.catch(next)` (`L50`).
- **Lưu ý bảo mật/nghiệp vụ phát hiện từ code:** Hệ thống kiểm tra `basketIds[0]` ở `L37` nhưng lại lưu `basketIds[basketIds.length - 1]` ở `L42` (cơ chế HPP có chủ đích cho challenge `basketManipulateChallenge`) — điểm kiểm thử biên rất đắt giá!

#### **U06 – `quantityCheckBeforeBasketItemUpdate()` + `quantityCheck()` (`routes/basketItems.ts`, dòng 65–100)**
- **Endpoint:** `PUT /api/BasketItems/:id` (`server.ts#L404`)
- **Đầu vào:** `req.params.id` (ID dòng giỏ hàng), `req.body.quantity`, `req.body.BasketId`, JWT user (kiểm tra `isDeluxe(req)`).
- **Đầu ra:**
  - Gọi `next()` nếu không truyền `req.body.quantity` hoặc hợp lệ cả giới hạn `limitPerUser` lẫn tồn kho `product.quantity`.
  - `next(Error 'No such item found!')` nếu `BasketItemModel` không tồn tại.
  - `next(Error 'No such product found!')` nếu `QuantityModel` không tồn tại.
  - `400 Bad Request` `'You can order only up to {{quantity}} items of this product.'` nếu vượt `limitPerUser` và không phải Deluxe.
  - `400 Bad Request` `'We are out of stock! Sorry for the inconvenience.'` nếu vượt `product.quantity`.
- **Các điểm rẽ nhánh chính (CFG / C2):** `L70` (`if (req.body.quantity)`), `L71` (`if (item == null)`), `L86` (`if (product == null)`), `L91` (`!limitPerUser || limitPerUser >= quantity || isDeluxe`), `L92` (`product.quantity >= quantity`), `L78` (`.catch(next)`).
- **Gợi ý kỹ thuật thiết kế test (Task 5):** **Bài mẫu kinh điển cho BVA & Decision Table** — giá trị biên quanh `limitPerUser` (`limit - 1`, `limit`, `limit + 1`) và quanh tồn kho `stock` (`stock - 1`, `stock`, `stock + 1`), kết hợp cờ `isDeluxe` (`true`/`false`).

---

### TV4 – Module M4: Checkout, Coupon & Order

#### **U07 – `applyCoupon()` (`routes/coupon.ts`, dòng 11–35)**
- **Endpoint:** `PUT /rest/basket/:id/coupon/:coupon` (`server.ts#L573`)
- **Đầu vào:** `req.params.id` (Basket ID), `req.params.coupon` (mã coupon mã hóa URI/Z85).
- **Đầu ra:**
  - `200 OK` `{ discount }` nếu giỏ tồn tại và coupon hợp lệ (còn hạn tháng hiện tại theo `security.discountFromCoupon`).
  - `404 Not Found` `'Invalid coupon.'` nếu giỏ tồn tại nhưng coupon sai/hết hạn (ghi `coupon: null` vào DB).
  - `next(Error 'Basket with id=<id> does not exist.')` nếu không tìm thấy giỏ hàng.
  - `next(error)` nếu DB lỗi ở `findByPk` hoặc `basket.update`.
- **Các điểm rẽ nhánh chính (CFG / C2):** `L14` (`params.coupon ? decodeURIComponent : undefined`), `L16` (`discount ? coupon : null`), `L18` (`basket != null`), `L20` (`if (discount)` → 200 vs 404), `L25` & `L31` (`.catch(next)`).
- **Phụ thuộc cần Stub/Mock:** `security.discountFromCoupon`, `BasketModel.findByPk`, `basket.update`.

#### **U08 – `placeOrder()` + `calculateApplicableDiscount()` (`routes/order.ts`, dòng 33–195)**
- **Endpoint:** `POST /rest/basket/:id/checkout` (`server.ts#L572`)
- **Đầu vào:** `req.params.id`, `req.body.UserId`, `req.body.couponData` (tùy chọn, base64), `req.body.orderDetails` (`paymentId`, `addressId`, `deliveryMethodId`), JWT khách hàng.
- **Đầu ra:**
  - `200 OK` `{ orderConfirmation: orderId }` sau khi tính tổng tiền, trừ tồn kho, áp dụng giảm giá & phí giao hàng, xử lý ví, ghi đơn vào `db.ordersCollection`, xuất PDF vào `ftp/order_<id>.pdf`, xóa `BasketItemModel` và reset `basket.coupon = null`.
  - `next(Error 'Basket with id=<id> does not exist.')` nếu `basket == null`.
  - `next(Error 'Insufficient wallet balance.')` nếu `paymentId === 'wallet'` nhưng `wallet == null` hoặc `wallet.balance < totalPrice`.
- **Các điểm rẽ nhánh nghiệp vụ chính (CFG / C2):**
  1. `basket != null` (`L38`) vs `null` (`L169`).
  2. Vòng lặp `basket.Products?.forEach` với `BasketItem != null` (`L69`) và giá `security.isDeluxe(req) ? deluxePrice : price` (`L80–L84`).
  3. Trong `calculateApplicableDiscount()` (`L178–L195`): coupon từ giỏ (`L179`) vs `req.body.couponData` hợp lệ theo chiến dịch (`L183`, `L189`) vs `return 0` (`L194`).
  4. `discount > 0` (`L105`) → trừ `discountAmount`.
  5. `req.body.orderDetails?.deliveryMethodId` (`L116`) & `deliveryMethodFromModel != null` (`L118`) & phí giao hàng Deluxe/thường (`L124`).
  6. `req.body.UserId` (`L138`) → `paymentId === 'wallet'` (`L139`) → `wallet != null && wallet.balance >= totalPrice` (`L141` — biên `balance = totalPrice - 0.01`, `totalPrice`, `totalPrice + 0.01`!).
- **Phụ thuộc cần Stub/Mock:** `BasketModel.findOne`, `QuantityModel.findOne/update`, `DeliveryModel.findOne`, `WalletModel.findOne/decrement/increment`, `BasketItemModel.destroy`, `db.ordersCollection.insert`, `security.*`, `fs.createWriteStream`.

---

### TV5 – Module M5: User Profile & Customer Feedback

#### **U09 – `updateUserProfile()` (`routes/updateUserProfile.ts`, dòng 15–44)**
- **Endpoint:** `POST /profile` (`server.ts#L635`)
- **Đầu vào:** `req.cookies.token`, `req.body.username`, `req.headers.origin`, `req.headers.referer`, `req.socket.remoteAddress`.
- **Đầu ra:**
  - Nếu đăng nhập hợp lệ và tìm thấy user: cập nhật `username`, cấp lại JWT token mới, lưu vào `authenticatedUsers`, đặt cookie `token` và redirect sang `<BASE_PATH>/profile`.
  - Nếu `loggedInUser` không tồn tại: `next(Error 'Blocked illegal activity by <ip>')`.
  - Nếu `UserModel.findByPk` lỗi: `next(error)`.
- **Các điểm rẽ nhánh chính (CFG / C2):** `L19` (`if (loggedInUser)` vs `else`), `L21` (`if (user != null)` vs `null`), `L23–L25` (điều kiện `origin`/`referer` & đổi `username`), `L37` (`.catch(next)`).
- **Phụ thuộc cần Stub/Mock:** `security.authenticatedUsers.get/put`, `security.authorize`, `UserModel.findByPk`, `user.update`, `challengeUtils.solveIf`.

#### **U10 – `captchas.verifyCaptcha()` (`routes/captcha.ts`, dòng 36–46)**
- **Endpoint:** Middleware xác thực bắt buộc cho `POST /api/Feedbacks` (`server.ts#L382`)
- **Đầu vào:** `req.body.captchaId`, `req.body.captcha` (đáp án người dùng nhập cho biểu thức toán học).
- **Đầu ra:**
  - Gọi `next()` (cho phép `finale-rest` tạo bản ghi `FeedbackModel`) nếu tìm thấy bản ghi `captcha` trong DB và `req.body.captcha === captcha.answer`.
  - `401 Unauthorized` `'Wrong answer to CAPTCHA. Please try again.'` nếu `captcha == null` hoặc đáp án không khớp (kể cả khác kiểu dữ liệu vì so sánh chặt `===`).
  - `next(error)` nếu truy vấn `CaptchaModel.findOne` phát sinh lỗi.
- **Các điểm rẽ nhánh chính (CFG / C2):**
  1. `CaptchaModel.findOne` resolve (`L37`) vs reject → `.catch(next)` (`L43`).
  2. `captcha != null` (True vs False).
  3. `req.body.captcha === captcha.answer` (True → `next()` vs False → `401`).
- **Phụ thuộc cần Stub/Mock:** `CaptchaModel.findOne`, `res.__`.
- **Liên kết sang Integration Test (Task 10–11):** TV5 sẽ kết nối `GET /rest/captcha` (`captchas()`) → `captchas.verifyCaptcha()` → `POST /api/Feedbacks` (`FeedbackModel` với setter sanitize `comment` & kiểm tra `rating` tại `models/feedback.ts`).
