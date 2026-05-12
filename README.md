แนวทางในการนำ AI-assisted development มาช่วยพัฒนาเครื่องมือทดสอบ (Test Tool) เพื่อเพิ่มความรวดเร็วในกระบวนการ QA และช่วยลด Manual workload ของทีม

Barcode Studio (Tkinter)
ไฟล์ในโฟลเดอร์นี้เป็นโปรแกรมสร้างบาร์โค้ด Code128 แบบออฟไลน์ (ไม่ส่งข้อมูลออกเน็ต)

ใช้งานแบบรันด้วย Python (แนะนำ)
ติดตั้ง Python 3.10+ (เลือกติ๊ก Add Python to PATH)
เปิด Command Prompt (cmd) แล้วเข้าโฟลเดอร์นี้
สร้าง venv และติดตั้งไลบรารี:
python -m venv .venv
.venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
รันโปรแกรม:
python barcode_studio.py
ทำเป็นไฟล์ .exe บน Windows (ปลอดภัยสุดคือ “สร้างเองจากโค้ด”)
วิธีนี้ช่วยให้คุณไม่ต้องดาวน์โหลดไฟล์ .exe จากคนอื่น (ลดความเสี่ยงมัลแวร์)

เปิด cmd ในโฟลเดอร์นี้ แล้วรัน:
build_windows.bat
ไฟล์ที่ได้จะอยู่ที่:
dist\BarcodeStudio.exe
หมายเหตุ: ไฟล์ .exe ที่สร้างด้วย PyInstaller บางครั้งอาจโดน Windows Defender เตือนผิดพลาด (False Positive) ได้
แนะนำให้สร้างจากเครื่องตัวเอง และอย่ารัน .exe ที่มาจากแหล่งไม่น่าเชื่อถือ

เงื่อนไขการกรอก
รองรับเฉพาะ A-Z, a-z, 0-9 และ - เท่านั้น (เช่น ABC-12345)
