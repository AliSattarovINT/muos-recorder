LANGS = ['English','Azərbaycan dili','Türkçe','Ελληνικά','Русский','简体中文','日本語']
TABLE = {}
for line in """Language|Dil|Dil|Γλώσσα|Язык|语言|言語
SETTINGS|Ayarlar|Ayarlar|Ρυθμίσεις|Настройки|设置|設定
Mode|Rejim|Mod|Λειτουργία|Режим|录音模式|録音モード
Gain dB|Gücləndirmə (dB)|Kazanç (dB)|Ενίσχυση (dB)|Усиление (дБ)|增益 (dB)|ゲイン (dB)
Limiter|Səviyyə məhdudlaşdırıcısı|Sınırlayıcı|Περιοριστής στάθμης|Лимитер|限幅器|リミッター
Low cut Hz|Aşağı tezliklərin kəsilməsi (Hz)|Bas kesme filtresi (Hz)|Αποκοπή χαμηλών (Hz)|Срез низких частот (Гц)|低切滤波器 (Hz)|ローカット (Hz)
Storage|Yaddaş kartı|Bellek kartı|Κάρτα μνήμης|Карта памяти|存储卡|保存先
Format|Fayl formatı|Dosya biçimi|Μορφή αρχείου|Формат файла|文件格式|ファイル形式
Rate Hz|Diskretləşmə tezliyi (Hz)|Örnekleme hızı (Hz)|Ρυθμός δειγματοληψίας (Hz)|Частота дискретизации (Гц)|采样率 (Hz)|サンプリング周波数 (Hz)
Pre-record s|Ön yazı (san.)|Ön kayıt (sn.)|Προεγγραφή (δευτ.)|Предзапись (с)|预录（秒）|プリレック（秒）
Monitor|Canlı dinləmə|Canlı dinleme|Ακρόαση εισόδου|Мониторинг|实时监听|入力モニター
Screen off s|Ekranın sönməsi (san.)|Ekran zaman aşımı (sn.)|Σβήσιμο οθόνης (δευτ.)|Отключение экрана (с)|息屏时间（秒）|画面消灯（秒）
Peak hold s|Pik səviyyəni saxlama (san.)|Tepe değeri tutma (sn.)|Διατήρηση κορυφής (δευτ.)|Удержание пика (с)|峰值保持（秒）|ピークホールド（秒）
Seek s|Sarma addımı (san.)|Atlama süresi (sn.)|Βήμα αναζήτησης (δευτ.)|Шаг перемотки (с)|快进和快退步长（秒）|スキップ間隔（秒）
Save at %|Saxlama həddi (batareya %)|Kaydetme eşiği (pil %)|Όριο μπαταρίας για αποθήκευση (%)|Автосохранение при заряде (%)|低电量自动保存 (%)|自動保存する電池残量 (%)
Voice|Nitq|Konuşma|Ομιλία|Речь|人声|音声
Concert|Konsert|Konser|Συναυλία|Концерт|音乐会|コンサート
Interview|Müsahibə|Röportaj|Συνέντευξη|Интервью|采访|インタビュー
Nature|Təbiət|Doğa|Φύση|Природа|自然环境|自然音
Manual|Əl ilə|Manuel|Χειροκίνητη|Вручную|手动|手動
ON|Aktiv|Açık|Ενεργό|Вкл.|开|オン
OFF|Deaktiv|Kapalı|Ανενεργό|Выкл.|关|オフ
BAT|Batareya|Pil|Μπαταρία|Заряд|电量|電池
free|boş yer|boş alan|διαθέσιμα|свободно|可用|空き
No mic|Mikrofon yoxdur|Mikrofon yok|Χωρίς μικρόφωνο|Нет микрофона|无麦克风|マイク未接続
Ready|Hazır|Hazır|Έτοιμο|Готово|就绪|準備完了
Saved|Saxlanıldı|Kaydedildi|Αποθηκεύτηκε|Сохранено|已保存|保存しました
Settings saved|Ayarlar saxlanıldı|Ayarlar kaydedildi|Οι ρυθμίσεις αποθηκεύτηκαν|Настройки сохранены|设置已保存|設定を保存しました
RENAME|Adı dəyiş|Yeniden adlandır|Μετονομασία|Переименовать|重命名|名前を変更
Delete this recording?|Bu səs yazısı silinsin?|Bu kayıt silinsin mi?|Να διαγραφεί αυτή η ηχογράφηση;|Удалить эту запись?|要删除这条录音吗？|この録音を削除しますか？
Recording options|Yazı seçimləri|Kayıt seçenekleri|Επιλογές ηχογράφησης|Действия с записью|录音选项|録音ファイルの操作
Cannot be undone|Bu əməliyyatı geri qaytarmaq olmur|Bu işlem geri alınamaz|Η ενέργεια δεν αναιρείται|Отменить действие нельзя|此操作无法撤销|この操作は取り消せません
Record|Yazıya başla|Kaydı başlat|Έναρξη εγγραφής|Начать запись|开始录音|録音開始
Play|Dinlə|Oynat|Αναπαραγωγή|Воспроизвести|播放|再生
Delete options|Sil və ya arxivlə|Sil veya arşivle|Διαγραφή ή αρχείο|Удалить или в архив|删除或归档|削除・アーカイブ
Adjust gain|Səs səviyyəsi − / +|Kazanç − / +|Ενίσχυση − / +|Усиление − / +|增益 − / +|ゲイン − / +
Arm pre-record|Ön yazını başlat|Ön kaydı başlat|Έναρξη προεγγραφής|Включить предзапись|启动预录|録音待機
Rename|Adı dəyiş|Yeniden adlandır|Μετονομασία|Переименовать|重命名|名前を変更
Exit|Çıxış|Çıkış|Έξοδος|Выход|退出|終了
Browse|Yazı seç|Kayıt seç|Επιλογή εγγραφής|Выбрать запись|选择录音|録音を選択
Save|Saxla|Kaydet|Αποθήκευση|Сохранить|保存|保存
Cancel|Ləğv et|İptal|Ακύρωση|Отмена|取消|キャンセル
Pause|Fasilə ver|Duraklat|Παύση|Пауза|暂停|一時停止
Resume|Davam et|Devam et|Συνέχεια|Продолжить|继续|再開
Stop|Dayandır|Durdur|Διακοπή|Остановить|停止|停止
Stop and save|Dayandır və saxla|Durdur ve kaydet|Διακοπή και αποθήκευση|Остановить и сохранить|停止并保存|停止して保存
Seek|Geri / İrəli sar|Geri / İleri sar|Πίσω / Μπροστά|Назад / Вперёд|快退 / 快进|早戻し・早送り
Select character|Hərf seç|Karakter seç|Επιλογή χαρακτήρα|Выбрать символ|选择字符|文字を選択
Add|Əlavə et|Ekle|Προσθήκη|Добавить|添加|追加
Backspace|Son işarəni sil|Son karakteri sil|Διαγραφή χαρακτήρα|Стереть символ|退格|一字削除
Delete permanently|Birdəfəlik sil|Kalıcı olarak sil|Οριστική διαγραφή|Удалить навсегда|永久删除|完全に削除
Yes, delete|Bəli, sil|Evet, sil|Ναι, διαγραφή|Да, удалить|确认删除|削除する
Archive|Arxivə köçür|Arşivle|Αρχειοθέτηση|В архив|归档|アーカイブ
File operation failed|Fayl əməliyyatı alınmadı|Dosya işlemi başarısız oldu|Αποτυχία ενέργειας αρχείου|Ошибка при работе с файлом|文件操作失败|ファイル操作に失敗しました
No recordings|Hələ səs yazısı yoxdur|Henüz kayıt yok|Δεν υπάρχουν ηχογραφήσεις|Записей пока нет|暂无录音|録音はありません
PLAY|Dinləmə|Çalma|Ακρόαση|Прослушивание|播放|再生
REC|Yazılır|Kayıt|Εγγραφή|Запись|录音|録音
ARMED|Ön yazı|Ön kayıt|Προεγγραφή|Предзапись|预录|録音待機
PAUSE|Fasilə|Duraklatıldı|Παύση|Пауза|暂停|一時停止
OPEN|Açılır|Açılıyor|Άνοιγμα|Открытие|正在打开|準備中
SAVE|Saxlanılır|Kaydediliyor|Αποθήκευση|Сохранение|正在保存|保存中
CLIP|CLIP|CLIP|CLIP|КЛИП|削波|クリップ
Name exists|Bu adda fayl artıq var|Bu ad zaten kullanılıyor|Το όνομα χρησιμοποιείται ήδη|Имя уже занято|文件名已存在|同じ名前のファイルがあります
Renamed|Ad dəyişdirildi|Ad değiştirildi|Το όνομα άλλαξε|Имя изменено|已重命名|名前を変更しました
Cancelled|Ləğv edildi|İptal edildi|Ακυρώθηκε|Отменено|已取消|キャンセルしました
Deleted|Silindi|Silindi|Διαγράφηκε|Удалено|已删除|削除しました
Archived|Arxivə köçürüldü|Arşivlendi|Αρχειοθετήθηκε|В архиве|已归档|アーカイブしました
Empty|Boş|Boş|Κενό|Пусто|空文件|空ファイル
Unreadable|Oxunmur|Okunamıyor|Μη αναγνώσιμο|Не читается|无法读取|読み取り不可
Unavailable|Əlçatmazdır|Kullanılamıyor|Μη διαθέσιμο|Недоступно|不可用|利用不可
Connect USB mic|USB mikrofonu qoşun|USB mikrofonu bağlayın|Συνδέστε μικρόφωνο USB|Подключите USB-микрофон|请连接 USB 麦克风|USB マイクを接続してください
Card missing or read-only|Kart yoxdur və ya yazmaq mümkün deyil|Kart yok veya salt okunur|Η κάρτα λείπει ή είναι μόνο για ανάγνωση|Карты нет или она защищена от записи|未插卡或存储卡只读|カードがないか、書き込みできません
USB source not ready|USB girişi hazır deyil|USB girişi hazır değil|Η είσοδος USB δεν είναι έτοιμη|USB-вход не готов|USB 输入尚未就绪|USB 入力の準備ができていません
Audio timeout - check USB|Səs gəlmir. USB bağlantısını yoxlayın|Ses gelmiyor. USB bağlantısını kontrol edin|Δεν υπάρχει σήμα. Ελέγξτε τη σύνδεση USB|Нет сигнала. Проверьте подключение USB|无音频信号，请检查 USB 连接|音声信号がありません。USB 接続を確認してください
Audio unavailable|Səs cihazı əlçatan deyil|Ses aygıtı kullanılamıyor|Η συσκευή ήχου δεν είναι διαθέσιμη|Аудиоустройство недоступно|音频设备不可用|オーディオ機器を使用できません
Encoder/output error|Kodlaşdırma və ya səs çıxışı xətası|Kodlama veya ses çıkışı hatası|Σφάλμα κωδικοποίησης ή εξόδου ήχου|Ошибка кодирования или вывода звука|编码或音频输出错误|エンコードまたは音声出力のエラー
File write failed|Faylı yazmaq mümkün olmadı|Dosyaya yazılamadı|Αποτυχία εγγραφής αρχείου|Ошибка записи файла|文件写入失败|ファイルに書き込めませんでした
File close failed|Faylı bağlamaq mümkün olmadı|Dosya kapatılamadı|Αποτυχία κλεισίματος αρχείου|Ошибка закрытия файла|文件关闭失败|ファイルを閉じられませんでした
Auto stop: battery or space|Yazı dayandı. Batareya və ya yer azdır|Kayıt durdu. Pil veya alan yetersiz|Διακοπή λόγω χαμηλής μπαταρίας ή χώρου|Остановлено. Мало заряда или места|电量或空间不足，已自动停止|電池残量または空き容量不足で自動停止しました
File changed - cancelled|Fayl dəyişib. Əməliyyat ləğv edildi|Dosya değişti. İşlem iptal edildi|Το αρχείο άλλαξε. Η ενέργεια ακυρώθηκε|Файл изменён. Действие отменено|文件已更改，操作已取消|ファイルが変更されたためキャンセルしました
Battery or space low|Batareya və ya boş yer azdır|Pil veya boş alan yetersiz|Χαμηλή μπαταρία ή ανεπαρκής χώρος|Мало заряда или места|电量或存储空间不足|電池残量または空き容量が不足しています
Enable Pre-record in Settings|Ayarlarda ön yazını aktiv edin|Ayarlardan ön kaydı açın|Ενεργοποιήστε την προεγγραφή στις ρυθμίσεις|Включите предзапись в настройках|请在设置中开启预录|設定でプリレックを有効にしてください""".splitlines():
    row = line.split('|')
    assert len(row)==len(LANGS)
    TABLE[row[0]]=row
for key,text in {'SETTINGS':'Settings','Gain dB':'Gain (dB)','Low cut Hz':'Low cut (Hz)',
        'Rate Hz':'Sample rate (Hz)','Pre-record s':'Pre-record (s)','Screen off s':'Screen timeout (s)',
        'Peak hold s':'Peak hold (s)','Seek s':'Seek interval (s)','Save at %':'Auto-save at battery level (%)',
        'BAT':'Battery','No mic':'No microphone','OPEN':'Opening','SAVE':'Saving','ARMED':'Armed',
        'Cannot be undone':'This cannot be undone.','Name exists':'That name is already in use.'}.items():
    TABLE[key][0]=text
for alias,key in [('Name conflict','Name exists'),('WAV write error','File write failed'),('Audio timeout','Audio timeout - check USB')]:
    TABLE[alias]=TABLE[key]

def translate(key,lang):
    return TABLE[key][LANGS.index(lang)] if key in TABLE else key

def error_key(error, fallback='File operation failed'):
    return str(error) if str(error) in TABLE else fallback

def remaining(text,lang):
    h,m=[part.lstrip('0') or '0' for part in text[:-1].split('h')]
    return ['%sh%sm','%s saat %s dəq','%s sa %s dk','%s ω %s λ','%s ч %s мин','%s小时%s分','%s時間%s分'][LANGS.index(lang)]%(h,m)
