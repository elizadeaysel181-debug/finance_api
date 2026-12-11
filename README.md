# Şəxsi Maliyyə REST API-si (Personal Finance API)

Şəxsi gəlir və xərc qeydlərini idarə etmək üçün **FastAPI** və **SQLite** (`aiosqlite` və birbaşa SQL sorğuları) ilə hazırlanmış yüngül REST API.

## Quraşdırılma və İşə Salınma

1. Virtual mühit yaradın və aktivləşdirin:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```

2. Lazımi kitabxanaları yükləyin:
   ```bash
   pip install -r requirements.txt
   ```

3. Tətbiqi işə salın:
   ```bash
   uvicorn main:app --reload
   ```

4. Brauzerdə `http://127.0.0.1:8000/docs` ünvanına daxil olaraq Swagger UI interfeysini açın. Proqram işə düşəndə `finance.db` verilənlər bazası və `records` cədvəli avtomatik yaradılır.

## Autentifikasiya

Bütün `/records` endpoint-ləri üçün HTTP başlığında (header) `X-Token` göndərilməlidir.
- **Susmaya görə (default) token:** `secret-token-123`
- İstəyə görə `API_TOKEN` environment dəyişənini təyin etməklə bu dəyəri dəyişmək olar.

## AI Alətlərindən İstifadə Haqqında Qeyd

AI alətlərindən FastAPI layihə strukturunu, `lifespan` başlanğıc hadisələrini və header yoxlanışı zamanı yaranan xətaları başa düşmək və öyrənmək məqsədilə istifadə edilmişdir. Bütün kodlar və izahlar nəzərdən keçirilmiş və lokal mühitdə test edilmişdir.

## Suallar və Cavablar

**1. Token yoxlanışı üçün niyə middleware və ya dependency seçdin? Üstünlüyü nədir?**
Mən token yoxlanışı üçün birbaşa `/records` router-inə qoşulan FastAPI dependency (`Depends(verify_token)`) üsulunu seçdim. Bunun əsas üstünlüyü odur ki, bütün endpoint-lər üçün autentifikasiya məntiqini bir yerdə təkrar istifadə etməyə imkan verir və Swagger UI (`/docs`) səhifəsində `X-Token` başlığı tələbini avtomatik sənədləşdirir.

**2. Parametrləşdirilmiş sorğular niyə f-string ilə SQL qurmaqdan daha təhlükəsizdir? Zərər verə biləcək nümunə giriş göstər.**
Parametrləşdirilmiş sorğular (`?` yer tutucuları) istifadəçidən gələn məlumatları icra olunan SQL əmri kimi deyil, yalnız sadə dəyər kimi emal etdiyi üçün SQL injection hücumlarının qarşısını alır. Əgər f-string istifadə olunsaydı (məsələn, `f"DELETE FROM records WHERE id = {record_id}"`), bədniyyətli istifadəçi giriş kimi `1 OR 1=1` göndərərək cədvəldəki bütün qeydləri silə bilərdi.

**3. `RecordCreate` və `RecordResponse` modellərinin fərqi nədir və niyə onları ayrı saxlayırsan?**
`RecordCreate` modeli müştəridən gələn sorğu məlumatlarını yoxlayır və tərkibində `id` sahəsi olmur, çünki `id` verilənlər bazası tərəfindən avtomatik yaradılır. `RecordResponse` isə bu sahələri miras alaraq üzərinə bazadan qayıdan `id: int` sahəsini əlavə edir; onları ayrı saxlamaq istifadəçinin yaradılma zamanı saxta `id` göndərməsinin qarşısını alır.

**4. Müştəri düzgün token və gövdə ilə `POST /records` sorğusu göndərdikdə addım-addım nə baş verir? Sorğunun keçdiyi hər bir faylın adını çək.**
Sorğu əvvəlcə `main.py` faylına daxil olur, burada logging middleware başlanğıc vaxtını qeydə alır və sorğunu router-ə ötürür. Daha sonra `routers/records.py` faylı `auth.py` içindəki `verify_token` funksiyası ilə `X-Token` başlığını yoxlayır və Pydantic `schemas.py` faylındakı `RecordCreate` modeli əsasında JSON məlumatlarını təsdiqləyir. Ardınca `database.py` faylındakı `insert_record` funksiyası parametrləşdirilmiş `INSERT` sorğusu ilə məlumatı SQLite bazasına yazır, nəticə `RecordResponse` formatında `201` statusu ilə geri qayıdır və `main.py` status kodu ilə icra müddətini terminalda çap edir.

**5. Qarşılaşdığın ən çətin xəta (bug) nə idi və onu necə həll etdin?**
Əvvəlcə `X-Token` başlığını məcburi parametr kimi təyin etdiyim üçün başlıq ümumiyyətlə göndərilmədikdə FastAPI `401 Unauthorized` əvəzinə `422 Unprocessable Entity` xətası qaytarırdı. Bunu `auth.py` faylında `Header(default=None, alias="X-Token")` yazmaqla və `if not x_token or x_token != API_TOKEN` şərtini yoxlamaqla həll etdim ki, token göndərilməyəndə də `401` statusu qayıtsın.