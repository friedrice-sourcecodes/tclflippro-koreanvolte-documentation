# TCL Flip Pro · LG U+ VoLTE

TCL **4056L / Gflip5_USCC**, KaiOS 3.0, 펌웨어 **v5G5U**, Qualcomm QM215에서 확인한 무루팅 LG U+ 통화·문자 활성화 기록.
Codex (GPT-Astra 6.2) 사용
## 결과

- 사용자 확인: VoLTE 표시, 통화·문자 정상.
- 재부팅 및 이번 공장초기화 후에도 IMS 설정 유지를 DIAG 읽기로 확인.
- 펌웨어 교체 후 유지 여부, MMS, 장기 안정성은 미검증.
- 성공 후 SIP 응답과 PUID는 다시 수집하지 않아, 정확히 어떤 항목이 거절을 해소했는지는 미확정.

## 적용

1. 변경 전 설정을 백업한다. 이번 작업에서는 순정 GPT 파티션 58개도 별도 보존했다.
2. 순정 다이얼러에서 `##3424#` → **Enable Diag**. Serial은 끈다.
3. 아래 출처의 LG U+ MBN에서 EFS payload를 추출한다.
4. 기존 EFS 파일에 아래 값을 쓰고 다시 읽어 일치 여부를 확인한 뒤 재부팅한다.

| EFS 경로: `/nv/item_files/ims/` 아래 | 적용 내용 | 부팅·초기화 후 |
|---|---|---|
| `ims_operation_mode` | `02 → 0b`, 1바이트 | LG U+ 값 유지 |
| `ims_sip_config` | LG U+ payload, 1024바이트 | LG U+ 값 유지 |
| `qp_ims_reg_config_db` | LG U+ payload, 1024바이트 | LG U+ 값 유지 |
| `ims_user_agent` | 최초 시험 때 LG U+ payload 적용 | 순정 TCL 값으로 돌아옴 |

실제 성공 시험은 위 4개를 함께 쓴 뒤 재부팅했다. 앞의 3개만으로 최초 활성화되는지는 별도 시험하지 않았다. **전체 MBN 설치, MCFG 자동선택 변경, IMEI/RF 보정값 변경, 다른 기기의 NV 파티션 이식은 하지 않았다.**

이번 기기는 USB `05c6:901b` 또는 `05c6:903a`의 interface 1, bulk IN `0x83` / OUT `0x02`에서 DIAG에 접근했다. EFS subsystem `0x13`의 OPEN/READ/WRITE/CLOSE로 기존 파일을 변경했고, 삭제·생성·잘라내기 없이 같은 길이로 덮어썼다. 루팅·부트로더 언락·SPC 해제는 필요하지 않았다.

추출에 사용한 [mcfg_tools](https://github.com/Biktorgj/mcfg_tools)는 EFS 파일 앞에 메타데이터 1바이트를 포함한다. **이 도구의 출력에서는 그 1바이트를 제거한 payload를 쓴다.** 다른 추출기가 이미 제거한 경우에는 다시 제거하면 안 된다. 길이와 SHA-256은 [verified-settings.json](verified-settings.json) 참조.

## 짧은 분석

기존 ROW_Commercial 구성에서는 IMS bearer와 SIP REGISTER까지 진행됐지만, 서버가 `403 / NOT FOUND HOSTNAME FOR PUID`로 거절했다. 당시 PUID 도메인은 `sos.lte-lguplus.co.kr`이었다. LG U+ IMS 설정 적용 뒤 비행기 모드 재등록만으로는 변화가 없었고, **재부팅 후 통화·문자가 작동했다.**

EFS에 실제 저장한 설정이다. 이번 공장초기화 후에도 재적용 없이 동일 값을 읽었지만, 모든 초기화 방식이나 펌웨어 설치에서의 보존을 보장하는 자동 적용 기능은 아니다.

## B1 시험 — VoLTE 패치와 별개

NV 6828에서 B1 비트 하나만 켰다. 앞 8바이트는 `1a18000300010808 → 1b18000300010808`. 재부팅·이번 공장초기화 후에도 유지됐다.

**실제 B1 접속은 확인하지 못했다.** 관찰한 서빙셀은 B5 / EARFCN 2600이었다. 비트 활성화를 RF 하드웨어 지원이나 B1 개통 성공으로 해석하면 안 된다. VoLTE를 위해 이 변경이 필요한 것은 아니다.

## 복원

각 기기에서 변경 전에 읽은 원본 파일을 동일 경로에 되쓰고, 읽기 검증 후 재부팅한다. 전체 파티션 복원은 시험하지 않았다. 이 저장소에는 기기 전체 백업·가입자 식별정보·원본 SIP/DIAG 로그를 포함하지 않는다.

## 설정 출처

- [Pixel5-VoLTE-VoWiFi](https://github.com/stanislawrogasik/Pixel5-VoLTE-VoWiFi)
- MBN 경로: `QPST EFS Method/MBN/Nokia 8.3 5G/Korea/LGU/Commercial/mcfg_sw.mbn`
- MBN SHA-256: `5629942ee12e2061825e00c6d3a88d95b1f45165b589cd612bd9926d6447807f`
- 같은 저장소의 Magisk용 Pixel LGU MBN은 파일 해시가 다르지만, 추출한 EFS 63개·NV 15개는 위 MBN과 동일했다.
- [EfsTools](https://github.com/JohnBel/EfsTools) 소스로 EFS 쓰기 형식을 참고했다. 문서의 `uploadDirectory ... -v`는 MBN의 숫자 NV까지 쓰므로 이번의 제한된 파일 변경과 다르다.

검증일: 2026-12-05. 단일 기기의 시험 결과.

퀄컴 계열 KaiOS 기기들은 Diag 모드로 연결만 가능하다면 쉽게 패치가 가능할 것으로 보임
