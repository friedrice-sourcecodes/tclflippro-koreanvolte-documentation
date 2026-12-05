# TCL Flip Pro · LG U+ VoLTE

TCL **4056L / Gflip5_USCC**, KaiOS 3.0, 펌웨어 **v5G5U**, Qualcomm QM215에서 확인한 무루팅 LG U+ 통화·문자 활성화 기록.
Codex (GPT-Astra 6.2) 사용
## 결과

- 사용자 확인: VoLTE 표시, 통화·문자 정상.
- 재부팅 및 이번 공장초기화 후에도 IMS 설정 유지를 DIAG 읽기로 확인.
- 펌웨어 교체 후 유지 여부, MMS, 장기 안정성은 미검증.
- 성공 후 SIP 응답과 PUID는 다시 수집하지 않아, 정확히 어떤 항목이 거절을 해소했는지는 미확정.

## 적용

1. 변경 전 설정을 백업한다.
2. 순정 다이얼러에서 `##3424#` → **Enable Diag**. Serial은 끈다.
3. 아래 출처의 LG U+ MBN에서 EFS payload를 추출한다.
4. 기존 EFS 파일에 아래 값을 쓰고 다시 읽어 일치 여부를 확인한 뒤 재부팅한다.(이 과정은 본인이 사용하는 에이전트를 통해 진행하면 편함)
5. 작업 완료 후 adb를 통해서 추가적으로 로그를 읽어 검증 가능

| EFS 경로: `/nv/item_files/ims/` 아래 | 적용 내용 | 부팅·초기화 후 |
|---|---|---|
| `ims_operation_mode` | `02 → 0b`, 1바이트 | LG U+ 값 유지 |
| `ims_sip_config` | LG U+ payload, 1024바이트 | LG U+ 값 유지 |
| `qp_ims_reg_config_db` | LG U+ payload, 1024바이트 | LG U+ 값 유지 |
| `ims_user_agent` | 최초 시험 때 LG U+ payload 적용 | 순정 TCL 값으로 돌아옴 |

실제 성공 시험은 위 4개를 함께 쓴 뒤 재부팅했다. 앞의 3개만으로 최초 활성화되는지는 별도 시험하지 않았다. **전체 MBN 설치, MCFG 자동선택 변경, IMEI/RF 보정값 변경, 다른 기기의 NV 파티션 이식은 하지 않았다.**

이번 기기는 USB `05c6:901b` 또는 `05c6:903a`의 interface 1, bulk IN `0x83` / OUT `0x02`에서 DIAG에 접근했다. EFS subsystem `0x13`의 OPEN/READ/WRITE/CLOSE로 기존 파일을 변경했고, 삭제·생성·잘라내기 없이 같은 길이로 덮어썼다. 루팅·부트로더 언락·SPC 해제는 필요하지 않았다.

추출에 사용한 [mcfg_tools](https://github.com/Biktorgj/mcfg_tools)는 EFS 파일 앞에 메타데이터 1바이트를 포함한다. **이 도구의 출력에서는 그 1바이트를 제거한 payload를 쓴다.** 다른 추출기가 이미 제거한 경우에는 다시 제거하면 안 된다.

## 짧은 분석

기존 ROW_Commercial 구성에서는 IMS bearer와 SIP REGISTER까지 진행됐지만, 서버가 `403 / NOT FOUND HOSTNAME FOR PUID`로 거절했다. 당시 PUID 도메인은 `sos.lte-lguplus.co.kr`이었다. LG U+ IMS 설정 적용 뒤 비행기 모드 재등록만으로는 변화가 없었고, **재부팅 후 통화·문자가 작동했다.**

EFS에 실제 저장한 설정이다. 이번 공장초기화 후에도 재적용 없이 동일 값을 읽었지만, 모든 초기화 방식이나 펌웨어 설치에서의 보존을 보장하는 자동 적용 기능은 아니다.

## B1 시험 — VoLTE 패치와 별개

NV 6828에서 B1 비트 하나만 켰다. 앞 8바이트는 `1a18000300010808 → 1b18000300010808`. 재부팅·이번 공장초기화 후에도 유지됐다.

**실제 B1 접속은 확인하지 못했다.** 관찰한 서빙셀은 B5 / EARFCN 2600이었다. 비트 활성화를 RF 하드웨어 지원이나 B1 개통 성공으로 해석하면 안 된다. VoLTE를 위해 이 변경이 필요한 것은 아니다.

## OStore · appscmd — 앱 설치 (VoLTE 패치와 별개)

아래는 upstream 문서·소스에 근거한 준비 및 실행 절차다. **이 저장소의 TCL 4056L / v5G5U에서 완료한 실기 검증 기록은 아니다.** 앞의 무루팅 VoLTE 작업만으로 앱 설치 권한이나 설치용 소켓이 생기지는 않는다. OStore upstream의 대상은 KaiOS 3.1이므로 KaiOS 3.0에서의 호환성도 별도로 확인해야 한다.

### 1. 도구와 선행 조건 확인

- PC에 Android Platform Tools(`adb`)를 준비하고, 기기에서 ADB 연결을 허용한다. DIAG 연결과 ADB 연결은 별개다.
- 여기서는 **기기에서 실행하는 [gogogoghost/appscmd](https://github.com/gogogoghost/appscmd)**를 쓴다. [KaiOS 공식 PC용 appscmd](https://developer.kaiostech.com/docs/sfp-3.0/getting-started/env-setup/os-env-setup/)와 실행 위치·연결 방식이 다르다.
- 이 appscmd는 `/data/local/tmp/apps-uds.sock`에 명령을 보낸다. 해당 소켓을 제공하는 기기 측 설치 브리지와 접근 권한이 먼저 준비돼 있어야 한다. **바이너리 복사나 `appscmd daemon` 실행만으로 이 소켓이 만들어지지는 않는다.**
- upstream은 SELinux permissive를 선행 조건으로 안내한다. TCL v5G5U에서 그 조건과 설치 브리지를 마련하는 방법은 이 저장소에서 아직 검증하지 않았다. Nokia용 루팅·시스템 이미지를 TCL에 그대로 적용하지 않는다.

PC에서 다음을 확인한다.

```sh
adb devices
adb shell id
adb shell getenforce
adb shell ls -l /data/local/tmp/apps-uds.sock
```

`adb devices`에 기기가 나타나고, 설치 브리지 소켓에 접근할 수 있어야 다음 단계로 진행할 수 있다. 소켓이 없으면 먼저 해당 펌웨어에 맞는 설치 브리지 준비가 필요하다.

### 2. 기기용 appscmd 설치 및 확인

[appscmd 릴리스](https://github.com/gogogoghost/appscmd/releases/tag/0.1.0)에서 `appscmd` 바이너리를 내려받는다. 다음 명령은 PC에서 파일을 내려받은 폴더를 기준으로 실행한다.

```sh
adb push appscmd /data/local/tmp/appscmd
adb shell chmod 755 /data/local/tmp/appscmd
adb shell /data/local/tmp/appscmd list
```

앱 목록이 JSON으로 출력되는지 먼저 확인한다. `Unable to connect uds`가 나오면 설치 브리지 소켓의 존재·서비스 실행 상태·접근 권한을 점검한다. HTTP 데몬을 켜는 것만으로 해결되는 오류는 아니다.

### 3. OStore 설치

기존 `ostore`의 후속 프로젝트인 [OStore-Solid 릴리스](https://github.com/gogogoghost/ostore-solid/releases)에서 `ostore.zip`을 내려받는다. GitHub의 소스 코드 ZIP 대신 앱 설치용 ZIP을 사용한다. 직접 빌드한다면 [upstream 안내](https://github.com/gogogoghost/ostore-solid#development)에 따라 `bun install` 후 `./build.sh`를 실행하며, 결과는 `dist/ostore.zip`이다.

```sh
adb push ostore.zip /data/local/tmp/ostore.zip
adb shell /data/local/tmp/appscmd install /data/local/tmp/ostore.zip
adb shell /data/local/tmp/appscmd list
```

설치 결과와 목록을 확인한 뒤 휴대폰 앱 목록에서 OStore를 연다.

### 4. OStore용 appscmd 데몬 실행

별도 터미널에서 다음 명령을 실행한 상태로 유지한다.

```sh
adb shell /data/local/tmp/appscmd daemon
```

upstream 소스 기준으로 `server running on 127.0.0.1:5431...`가 출력된다. 이 데몬은 OStore의 HTTP 요청을 앞서 확인한 설치 브리지 소켓으로 전달한다. OStore를 완전히 종료했다 다시 열고 **Settings**에서 `appscmd` 모드의 감지 상태를 확인한다. OStore는 실행할 때 설치 백엔드를 탐색하며, 다른 사용 가능한 모드를 먼저 선택할 수도 있다.

목록의 앱 하나를 설치한 후 휴대폰 앱 목록에서 실행되는지 확인한다. 재부팅 후에도 OStore에서 설치하려면 데몬이 다시 실행돼 있어야 한다. 위 명령은 자동 시작을 등록하지 않는다.

### 5. 명령줄에서 앱 설치 및 오류 확인

OStore를 거치지 않고 ZIP을 설치할 수도 있다. 이 경우 HTTP 데몬은 필요 없지만 설치 브리지는 여전히 필요하다.

```sh
adb push application.zip /data/local/tmp/application.zip
adb shell /data/local/tmp/appscmd install /data/local/tmp/application.zip
adb shell /data/local/tmp/appscmd list
```

| 증상 | 확인할 사항 |
|---|---|
| ADB에 기기가 안 보임 | USB 케이블, ADB 활성화·연결 허용, PC 드라이버 |
| 바이너리 실행 거부·형식 오류 | 실행 권한과 기기용 ARM 바이너리 여부 |
| `Unable to connect uds` | `apps-uds.sock`을 제공하는 브리지와 접근 권한 |
| OStore에서 appscmd 미감지 | 데몬 실행 상태, `5431` 포트, OStore 재실행 |
| 목록은 나오지만 설치 실패 | 설치 응답, 패키지 형식·권한, KaiOS 3.0 호환성 |

구조와 명령은 [appscmd 사용법](https://github.com/gogogoghost/appscmd/blob/master/readme.md), [소켓 클라이언트](https://github.com/gogogoghost/appscmd/blob/master/src/uds.rs), [HTTP 데몬](https://github.com/gogogoghost/appscmd/blob/master/src/daemon.rs), [OStore 설치 모드](https://github.com/gogogoghost/ostore-solid#install-modes)를 참고했다. TCL에서의 설치 브리지 준비·OStore 설치·앱 실행·재부팅 후 동작은 추후 실기 검증 항목이다.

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

