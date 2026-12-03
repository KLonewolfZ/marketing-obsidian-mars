# marketing-obsidian-mars

ชุดโน้ต Obsidian ตัวอย่างสำหรับงานการตลาดและติดตามลูกค้า Subscription

## โครงสร้าง

| โฟลเดอร์ / ไฟล์ | เนื้อหา |
| --- | --- |
| `โปรเจกต์ตัวอย่าง.md` | โน้ตสาธิต Obsidian Flavored Markdown |
| `Templates/` | แม่แบบประชุมรายสัปดาห์และรายเดือน (ใช้กับ core plugin Templates) |
| `แผนการตลาด.canvas` | แผนผังความคิดแผนการตลาดแบบกล่องข้อความ |
| `แผนการตลาด/` | แผนการตลาดแยกเป็นโน้ต 9 หัวข้อ + แคนวาสที่ลิงก์โน้ตทั้งหมด |
| `ลูกค้า/` | ตาราง `ตารางลูกค้า.base`, โน้ตสรุป และโน้ตลูกค้าตัวอย่าง 200 ไฟล์ |
| `index.html` | หน้าแรกที่ลิงก์ไปหน้าเว็บทั้งสองหน้า |
| `web/marketing-plan.html` | หน้าเว็บแผนการตลาด 8 ขั้นตอน |
| `web/customer-dashboard.html` | แดชบอร์ดลูกค้า Subscription (เปิดในเบราว์เซอร์ได้เลย ต้องต่ออินเทอร์เน็ตเพื่อโหลด d3) |

## วิธีใช้

1. Clone repo นี้ แล้วเปิดโฟลเดอร์เป็น vault ใน Obsidian
2. เปิด Settings → Core plugins → **Templates** และ **Bases**
3. ตั้ง Template folder location เป็น `Templates`

> [!warning] ข้อมูลตัวอย่าง
> ตัวเลขในแผนการตลาดและข้อมูลลูกค้าทั้ง 200 รายเป็นข้อมูลสุ่มสำหรับสาธิต ไม่ใช่ข้อมูลจริง

## การทดสอบ

GitHub Actions (`.github/workflows/tests.yml`) รันทุกครั้งที่ push เข้า `main` หรือเปิด Pull Request

- **Obsidian files** (`tests/test_vault.py`): ตรวจว่าแคนวาสและไฟล์ `.base` ถูกต้อง, frontmatter ของโน้ตอ่านได้, ลิงก์ในแผนการตลาดไม่เสีย, โน้ตลูกค้ามีครบ 200 ราย (ฟรี 120 / จ่ายเงิน 80) และข้อมูลในแดชบอร์ดตรงกับโน้ต
- **Web pages** (`tests/pages.mjs`): เปิดทั้ง 3 หน้าใน Chromium ที่ความกว้าง 1200px และ 400px แล้วตรวจว่าไม่มี error, ไม่ล้นด้านข้าง และแสดงเนื้อหาหลักครบ

รันในเครื่อง:

```bash
pip install pyyaml pytest && pytest -q tests/test_vault.py
npm install --no-save playwright && npx playwright install chromium && node tests/pages.mjs
```
