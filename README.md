# TCL Flip Pro · LG U+ VoLTE

OpenAI Codex에서 GPT-6.1 Sol을 사용해 로그를 분석하고, 설정 파일을 검증하고, 작업 내용을 정리했음. 실제 단말 조작과 발신·문자·착신 시험은 직접 진행. 아래 내용은 TCL Flip Pro(언락, US Cellular판) 한 대에서 확인한 기록.

<img width="240" height="320" alt="2026-12-05-21-26-23" src="https://github.com/user-attachments/assets/15a3ac01-033b-474a-8b3f-c1c0c2de7151" />

TCL **4056L / Gflip5_USCC**, KaiOS 3.0, 펌웨어 **v5G5U**, Qualcomm QM215에서 확인한 
**무루팅 LG U+ VoLTE 발신·문자 활성화 및 착신 해결 방법**.
대한민국에 이 기기를 보유한 사람이 나 혼자일 것 같지만 보존의 차원에서 repo로 만들어놓음.

비슷한 맥락으로 KaiOS 스냅드래곤 기기들은 DIAG와 adb 디버깅만 가능하다면 3사 패치가 모두 가능할 것으로 추측함.

## 확인 결과

- LG U+ IMS 설정 적용 후 VoLTE 표시·발신·문자 동작 확인.
- 최종 AT 태그 적용 후 DIAG에서 IMS 등록과 내부 AT 앱 등록 확인.
- **실제 착신 성공.**
- 루팅·부트로더 언락·모뎀 바이너리 패치 없이 DIAG EFS 변경으로 적용.

검증일: **2026-12-05 (한국 시간)**. 단일 기기의 결과다. 최종 성공 통화의 전체 SIP 흐름은 별도 수집하지 않았으며, 최종 변경 후 발신·SMS 재시험, MMS, 장기 안정성 및 업데이트 후 보존은 별도 미검증이다.

결과적으로 LG U+의 메인 밴드인 Band 1로 통신이 안 돼서 그런지 계속 끊긴다거나 종종 인증코드 받는 확인 문자들이 안 온다거나 하는 경우가 있음.
비행기모드로 재연결해주면 정상작동하지만 하루 동안 몇 시간 간격으로 발생하는 것으로 추측되고 실사용에는 조금 무리가 있어보임.


## 요구사항과 준비 파일

- [VoLTE·OStore·appscmd 요구사항 및 설치 선행 조건](REQUIREMENTS.md)
- [개인 단말 백업이 아닌 LG U+ 공통 설정 ZIP](volte-reference-files.zip) · [SHA-256](volte-reference-files.sha256)
- [공식 OStore·appscmd 파일 다운로드 도구](fetch_files.py) · [버전·해시 목록](files-manifest.json)
- [선택적 Python DIAG 의존성](requirements-diag.txt)

OStore·appscmd는 내부 메뉴 기능으로 작동하지만 완벽히 작동한다고 보기는 어렵다. **외부 앱 설치 시 설치 파일을 단말 내부 저장소로 옮겨야 한다.**

## 적용 순서

1. 본인 단말에서 변경 대상 EFS 파일을 각각 읽어 원본을 백업한다.
2. 순정 다이얼러에서 `##3424#` → **Enable Diag**. Serial은 끈다.
3. LG U+ MBN에서 추출한 초기 활성화 설정을 적용한다.
4. 아래의 **영상 기능 태그 치환**을 적용한다.(내부 카메라가 없고 OS 차원에서 영상통화 지원이 없는 것으로 알고 있음)
5. 쓴 파일을 다시 읽어 바이트 단위로 검증하고 재부팅한다.
6. DIAG를 다시 켜고, 비행기 모드를 켰다 꺼 IMS를 재등록한다.
7. AT 광고·내부 앱 등록을 확인한 뒤 실제 착신을 시험한다.

[성공 구성과 상세 적용 방법](docs/successful-method.md) · [오프라인 태그 수정 도구](tools/patch_video_tag.py)

## 초기 LG U+ 활성화 설정

| `/nv/item_files/ims/` 아래 경로 | 적용 내용 |
|---|---|
| `ims_operation_mode` | `02 → 0b`, 1바이트 |
| `ims_sip_config` | LG U+ payload, 1024바이트 |
| `qp_ims_reg_config_db` | LG U+ payload, 1024바이트 |

최초 성공 시험에서는 `ims_user_agent`에도 LG U+ payload를 함께 적용했다. 이후 순정 TCL 값으로 돌아왔고 최종 성공 상태도 TCL 값이었다. 위 3개만으로 최초 활성화하는 조합을 별도로 분리 시험한 것은 아니다.

추출에 사용한 [mcfg_tools](https://github.com/Biktorgj/mcfg_tools)의 출력은 EFS 파일 앞에 메타데이터 1바이트가 포함돼 있었다. **그 출력에서는 메타데이터 1바이트를 제거한 payload를 사용한다.** 이미 제거한 추출 결과에 다시 적용하면 안 된다.

## 착신 해결: video 태그를 AT로 치환

대상은 **`/nv/item_files/ims/IMSVideoDynamicConfig`**다.

- 검증한 파일: **1024바이트, 오프셋 `0x00`의 버전 바이트 `01`**.
- 오프셋 `0x01`부터 128바이트인 문자열 필드만 변경.
- `video` + NUL 패딩 → **`description="AT"` + NUL 패딩**.
- 버전 바이트 및 오프셋 `0x81` 이후 데이터는 그대로 보존.
- 최종 `IMSVoiceDynamicConfig`의 문자열은 `audio` 상태.

```sh
python3 tools/patch_video_tag.py IMSVideoDynamicConfig.original.bin IMSVideoDynamicConfig.AT.bin
```

이 도구는 **PC에서 파일 사본만 생성**한다. DIAG 읽기·쓰기나 재부팅을 하지 않는다. 생성한 파일은 기존 DIAG EFS 도구로 해당 경로에만 적용한다.

이 변경은 video 태그를 보존하면서 별칭을 추가하는 방식이 아니라 **영상 기능 태그 자리를 AT로 대체**한다. 이 기기에는 전면 카메라가 없고 영상통화를 쓸 일도 없어, 이 사용 환경에서는 영상 태그를 바꿔도 지장이 없었다. 음성 MMTEL·SMS 태그는 최종 등록 로그에 유지됐다.

성공 시 확인한 내부 로그:

```text
SCN::qpSipRegisterWithDispatcher | Enter. n_pFeatureTag = description="AT"
addAppEntry()| Entry StrId = description="AT"
CAppManager::AddedApplication - New application: description="AT"
```

REGISTER와 인증 후 `200 OK`의 Contact에도 AT가 포함됐다. 이후 실제로 전화를 받아 착신 성공을 확인했다.

## 복원

본인 단말에서 보관한 변경 전 원본 파일을 같은 EFS 경로에 복원하고, 다시 읽어 일치 확인 후 재부팅한다. 영상 태그만 되돌릴 때는 원래 `IMSVideoDynamicConfig`를 사용한다. 전체 IMS 설정을 되돌리려면 각 파일의 별도 원본 백업이 필요하다.

초기 활성화 설정은 당시 재부팅·공장초기화 후 보존을 확인했다. **공장초기화로 EFS 설정이 원복되지 않음.** 확실한 복원 방법은 보관한 원본 파일을 다시 쓰는 것이다.
업데이트가 끊긴 거나 다름없어서 사실상 영구적용이라고 볼 수 있다.

## 설정 출처

- [Pixel5-VoLTE-VoWiFi](https://github.com/stanislawrogasik/Pixel5-VoLTE-VoWiFi)
- MBN 경로: `QPST EFS Method/MBN/Nokia 8.3 5G/Korea/LGU/Commercial/mcfg_sw.mbn`
- MBN SHA-256: `5629942ee12e2061825e00c6d3a88d95b1f45165b589cd612bd9926d6447807f`
- DIAG EFS 형식 참고: [EfsTools](https://github.com/JohnBel/EfsTools)
