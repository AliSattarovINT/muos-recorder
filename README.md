# RECORDER for muOS

**A pocket voice recorder for the Anbernic RG35XX SP** · v2.1.0 · **Author: Ali Sattarov**

**[Download RECORDER 2.1.0](https://github.com/AliSattarovINT/muos-recorder/releases/download/v2.1.0/RECORDER-2.1.0-muOS.zip)** · [Installation](#install) · [Controls](#controls) · [Azərbaycan dilində](#azərbaycan-dilində)

**Salam!** I’m Ali Sattarov. I’m Azerbaijani, and *salam* is how we say hello back home.

RECORDER started with a question I had while looking at my little flip console. Could I plug my EarPods into it and use the mic to record a voice memo?

It turns out I could. If you have an RG35XX SP running muOS and a compatible USB-C mic, give it a try. Press **A** to record, say a few words, then press **B** to save. Pick your recording and press **X** to hear it back. Everything stays on your SD card, and you can record offline.

## On the RG35XX SP

| Recording with Apple USB-C EarPods | Playback |
|:---:|:---:|
| [![Live EarPods recording at 48000 Hz with a dBFS meter and waveform](docs/screenshots/recording.png)](docs/screenshots/recording.png) | [![Voice memo playback with peak marker](docs/screenshots/playback.png)](docs/screenshots/playback.png) |

| Recording library | Settings |
|:---:|:---:|
| [![Recording list showing duration, size and free recording time](docs/screenshots/library.png)](docs/screenshots/library.png) | [![Settings for gain, limiter, filters, storage, format and pre-record](docs/screenshots/settings.png)](docs/screenshots/settings.png) |

| Azərbaycan dili | Delete confirmation |
|:---:|:---:|
| [![Settings in Azerbaijani](docs/screenshots/az.png)](docs/screenshots/az.png) | [![Confirmation before permanently deleting a recording](docs/screenshots/confirm.png)](docs/screenshots/confirm.png) |

Captured directly on an Anbernic RG35XX SP running RECORDER 2.1.0. The recording screen shows live Apple USB-C EarPods input. The library and playback examples use demo files.

## What changed in 2.1.0

- Preview seven interface languages in Settings and save your choice with **A**.
- Read durations and file sizes in aligned columns. The selected recording has an amber marker.
- Follow the larger timer and red recording controls. Button labels change when you pause or resume.
- Static menus redraw when their contents change. The live meter refreshes up to 20 times per second, independently of the audio sample rate.

## What you can record

You can grab a quick voice memo, record a rehearsal or sit down with someone for an interview. The live meter and waveform show you what the mic is picking up, and the screen tells you how much recording time you have left.

If you’ve ever hit Record just as a bird finished singing, try the five-second pre-record option. Turn it on and press **R2** to start listening. When you press **A**, RECORDER includes the last few seconds it heard.

| Tested setup | Details |
|---|---|
| Handheld | Anbernic RG35XX SP, 640 × 480 |
| Firmware | muOS 2601.0 Jacaranda, Linux 4.9.170, aarch64 |
| Microphone | Apple USB-C EarPods via PipeWire |
| Recording | Mono, 44.1 or 48 kHz, 16-bit WAV or MP3 at 128, 192 or 320 kbps |
| Storage | SD1 or SD2, selected in Settings |

I tested RECORDER with the setup above. On my SP, the 3.5 mm jack worked for playback only. I haven’t tested other handhelds or firmware builds yet.

## Install

1. Extract **RECORDER-2.1.0-muOS.zip** on your computer. Back up your card first.
2. Copy the **RECORDER** folder from `MUOS/application/` into the same path on SD1. Keep the existing MUOS folder and other apps. On an upgrade, preserve your own `settings.json`.
3. If USB capture already works, skip the driver. If it doesn’t, see [USB audio setup](#usb-audio-setup) below.
4. Safely eject the card, boot muOS and open **Applications → RECORDER**. Connect your microphone. Its name should appear beside the sample rate.
5. Make a short test recording. Speak, watch the meter, press **B**, wait for **Saved**, then select the file and press **X**.

The app expects Python 3.11 with audioop, SDL2, SDL2_gfx, SDL2_ttf, Liberation Sans Bold, Noto Sans SC and JP, PipeWire, wpctl, pw-record, pw-play, aplay, FFmpeg with libmp3lame and ffprobe. It reads the built-in muOS-Keys controller directly.

## USB audio setup

Some Jacaranda installations lack USB audio support. The optional helper retrieves three third-party Linux kernel modules from [lorencouse’s RG35XX SP project](https://github.com/lorencouse/muos-rg35xx-sp-bluetooth/tree/39eb5b2f1cb0f2931bc6d1c183d9562945aa1a16/MUOS/application/Bluetooth/modules). The binaries are **not included** in this distribution.

**Only for the tested kernel build.** Check `uname -r` and `uname -v` on your handheld. They must match `4.9.170` and `#11 SMP PREEMPT Wed Dec 24 23:14:11 CST 2025`. Kernel modules run with full privileges. A mismatch or driver fault can freeze the device. Review the source and helper before proceeding.

From the extracted folder on your computer, use Python 3 to download and verify the modules.

```sh
python3 fetch_usb.py
```

Copy the resulting `MUOS/application/RECORDER/modules/` to that same location on SD1. Copy `MUOS/init/recorder-usb.sh` into SD1’s `MUOS/init/`. Enable **Configuration → Advanced Settings → User Init Scripts** and reboot. The script checks the build and file hashes before loading the modules. Never force-load them.

### Optional EarPods integration

Copy either script from `MUOS/init/` to the same folder on SD1, enable User Init Scripts and reboot. These services run system-wide, even when RECORDER is closed.

- **recorder-route.sh** selects EarPods when connected and the built-in speaker when disconnected. Lower the volume before unplugging.
- **earpods-remote.sh** handles inline volume and centre-button events. A single click starts or stops recording in RECORDER. Outside RECORDER it also supports Songo#5 controls. Omit this script if another service handles your remote.

To disable a helper, move its script out of the init folder and reboot. Keep your recordings folder when uninstalling.

## Controls

In 2.1.0 each button has its own label. Red highlights **Record** and **Stop and save**. The A button changes to **Pause** during recording and **Resume** while paused.

Press **START → Language**, use **← / →** to preview a language, then **A** to save or **B** to cancel. Choose English, Azərbaycan dili, Türkçe, Ελληνικά, Русский, 简体中文 or 日本語. When updating, copy the complete app folder including `languages.py`.

| Button | Action |
|---|---|
| A | Start recording from the library. Press again to pause, then once more to resume |
| B | Stop and save a recording, stop playback or cancel a menu |
| X | Play the highlighted file |
| ↑ / ↓ | Browse files or settings |
| ← / → | Seek during playback or change a setting |
| L1 / R1 | Adjust digital gain while recording |
| L2 | Rename a take. Pick characters with ← / →, add with A, erase with X, save with START |
| R2 | Arm the five-second buffer when enabled |
| Y | Open the selected recording’s options. Press **A** to archive it or **X** to open “Delete this recording?” Press **A** again to confirm permanent deletion or **B** to cancel |
| START | Settings. A saves, B or START cancels |
| SELECT | Exit |

## Choosing a recording setup

Start with **Voice** for notes. **Concert** starts at −18 dB digital gain, **Interview** at −3 dB and **Nature** at +3 dB. **Manual** lets you adjust gain, limiter and low-cut filter yourself. The live dBFS meter holds peaks and flags clipping. Digital gain cannot repair distortion that already happened in the microphone. Check a loud passage before a full take.

At 48 kHz, mono WAV uses about **346 MB per hour**. For longer sessions, 128 kbps MP3 uses roughly **58 MB per hour**. The header estimates total card capacity after a 64 MB reserve. Each take stops after three hours. The battery threshold and screen timeout are adjustable.

Closing the lid during recording can turn off the backlight. Disable system lid suspend and idle sleep first, then test on your own unit. A sleeping console cannot keep recording. Monitoring is optional and may introduce latency.

## Finding your recordings

SD1 uses `/mnt/mmc/ROMS/RECORDER/`. SD2 uses `/mnt/sdcard/ROMS/RECORDER/`. Switching cards changes the list without moving existing takes. Archived files live under `.archive/` in that card’s recording folder. Open hidden folders in a file manager to recover them.

## Troubleshooting

- **No mic** — check the USB connection, driver compatibility and PipeWire input. A working headphone output alone does not confirm microphone access.
- **Empty or unreadable file** — preserve the original before troubleshooting. A zero-byte file contains no recoverable samples.
- **Frozen USB audio** — avoid repeated mixer commands. Save other work and use a normal restart. A driver lockup occurred during development. Long sessions, every headset and every lid configuration have not been validated.
- **Reporting a bug** — include the firmware, kernel build, microphone model and steps to reproduce. Leave private recordings and credentials out of public issues.

## Why I built RECORDER

I wanted to be able to flip open my SP, press a button and get an idea down before I forgot it. I also wanted to hear a rehearsal back without having to reach for my phone. The SP already had a screen, buttons I could find by feel and room for two SD cards. It seemed a shame to leave all that in my pocket.

One of my favourite things about building RECORDER was getting to open the settings on this little handheld and see **Azərbaycan dili** there. There’s something special about seeing a device you use every day speak your own language. I hope you get a little of that feeling too.

If you’re trying it for the first time, I’d start with **Voice · WAV · 48000 Hz**. Look for your mic’s name next to the sample rate, record ten seconds of speech and listen back. If **CLIP** keeps flashing, move the mic a little farther away and try again.

I’d love to hear what you end up recording with your SP. [Drop me a note on GitHub](https://github.com/AliSattarovINT/muos-recorder/issues), even if it’s just to tell me which mic worked for you. That might help the next person who comes along with the same question I had.

Thanks for giving my little project a try!

**Ali Sattarov**

## Azərbaycan dilində

**Salam, əziz həmvətənlilərim, xoş gəlmisiniz!**

Bu balaca konsolun ekranı da var, düymələri də, üstəlik, iki yaddaş kartı üçün yeri var. Bir gün düşündüm ki, görəsən, qulaqlığımı qoşub bununla səs də yaza bilərəm? **RECORDER** elə bu sualdan yarandı.

Özüm azərbaycanlıyam. Ona görə də bu balaca konsolda menyunu açıb hər şeyi öz dilimizdə görməyin mənim üçün ayrı bir ləzzəti var. Siz də tətbiqi Azərbaycan dilində işlətmək istəsəniz, **START** düyməsini basın, **Language** bölməsində **← / →** ilə **Azərbaycan dili** seçimini tapıb **A** ilə təsdiqləyin.

İstər ağlınıza gələn bir fikri unutmadan səslə qeyd edin, istər musiqi məşqinizi yazıb sonra qulaq asın. Bunun üçün Anbernic RG35XX SP-yə uyğun USB-C mikrofon və ya mikrofonlu qulaqlıq qoşun. Mən özüm Apple USB-C EarPods ilə sınaqdan keçirmişəm.

İlk dəfə yoxlayanda ekranda **48000 Hz** yazısının yanında mikrofonun adını axtarın. Adı görünürsə, **A** düyməsini basıb bir-iki kəlmə deyin. Danışdıqca ekrandakı səs göstəricisi hərəkət edəcək. **B** ilə yazını dayandırın. Yazı yadda saxlanandan sonra onu siyahıdan seçib **X** ilə dinləyin.

**START** menyusundan mikrofonun həssaslığını tənzimləyə, yazının formatını (WAV və ya MP3) və hansı karta yazılacağını seçə bilərsiniz. Yazılarınız öz yaddaş kartınızda qalır. İnternetə də ehtiyac yoxdur.

Bu balaca konsolla nələr yazdığınızı bilmək mənə də maraqlıdır. Vaxtınız olsa, [burada mənə yazın](https://github.com/AliSattarovINT/muos-recorder/issues). Nəsə ürəyinizcə olmasa, onu da çəkinmədən deyin.

**Xoş günlərdə işlədəsiniz!**<br>
Əli Səttarov

## Author and credits

**Ali Sattarov** created RECORDER for the RG35XX SP. Independent community project. Thanks to the muOS, PipeWire, ALSA, FFmpeg and SDL communities and the authors of the linked USB audio modules.
