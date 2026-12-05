# 작업 요구사항과 필요한 파일

이 문서는 OpenAI Codex에서 GPT-6.1 Sol을 사용해 로그를 분석하고, 설정 파일을 검증하고, 작업 내용을 정리했다. 실제 단말 조작과 발신·문자·착신 시험은 직접 진행했다. 아래 내용은 TCL Flip Pro 한 대에서 확인한 기록이다.

## 검증 범위

| 작업 | 이 저장소에서의 상태 |
|---|---|
| TCL 4056L / v5G5U LG U+ VoLTE | 발신·문자 초기 동작, AT 앱 등록 및 실제 착신 성공 확인 |
| OStore-Solid | 내부 메뉴 기능은 작동하나, 완벽하게 동작하는 상태는 아님 |
| 기기용 appscmd | OStore와 함께 사용하는 도구. 전체 명령·설치 경로의 완전한 동작은 별도 검증하지 않음 |

**외부 앱 설치 시 설치 파일을 단말 내부 저장소로 옮겨야 한다.** 내부 메뉴에서의 동작과 모든 외부 앱의 설치·실행 호환성은 구분한다.

VoLTE의 무루팅 DIAG 변경 성공이 앱 설치 권한 확보를 의미하지는 않는다. OStore와 appscmd 원 프로젝트의 대상은 KaiOS 3.1 / Nokia 2780이며 이 단말은 KaiOS 3.0이다.

## VoLTE

필요한 것:

- 검증 대상 TCL Flip Pro 4056L / v5G5U, LG U+ SIM, 데이터 연결, USB 데이터 케이블.
- `##3424# → Enable Diag`로 열리는 DIAG 인터페이스와 이를 읽고 쓸 수 있는 PC 도구.
- 변경 전 본인 단말의 EFS 원본 백업. 단말 백업은 공개 저장소에 올리지 않는다.
- [공통 설정 묶음](volte-reference-files.zip), [성공 절차](docs/successful-method.md), [AT 오프라인 수정 도구](tools/patch_video_tag.py).
- Python 3.9 이상. 오프라인 AT 변환과 아래 다운로드 도구는 Python 표준 라이브러리만 사용한다.
- Python으로 DIAG 도구를 별도 구현·운용하는 경우 선택적으로 `python3 -m pip install -r requirements-diag.txt`. 이 목록만 설치해도 DIAG 업로더가 생기는 것은 아니다. 기존 EFS 도구 또는 직접 검증한 도구가 필요하다.

`volte-reference-files.zip`은 공개 LG U+ MBN에서 추출한 공통 payload와 설정 본문이다. 단말에서 덤프한 파일이 아니다. ZIP의 `manifest.json`에 EFS 경로·크기·해시·출처를 기록했다. **이미 추출 메타데이터를 제거했으므로 ZIP 안 파일에서 첫 바이트를 다시 제거하지 않는다.** 전체 디렉터리 업로드 대신 성공 절차의 파일 목록을 기준으로 적용한다.

이 묶음에는 기기별 `IMSVideoDynamicConfig`가 없다. 영상 설정은 **각자 기기에서 읽은 1024바이트 버전 1 원본**으로 AT 수정 파일을 생성한다. 다른 버전이라면 이 도구는 거부한다.

EFS 변경은 공장초기화로 되돌아간다고 기대하지 않는다. 초기 설정은 실제 초기화 후에도 남았고, 최종 AT 변경의 초기화 보존은 별도 미시험이다. 원복은 **본인 단말 원본을 같은 EFS 경로에 되쓰기 → 읽기 검증 → 재부팅**으로 한다.

## OStore · appscmd 파일 받기

필요한 공식 파일은 [files-manifest.json](files-manifest.json)에 버전과 SHA-256으로 고정했다.

```sh
python3 fetch_files.py
```

공식 GitHub 릴리스에서 `downloads/appscmd`와 `downloads/ostore.zip`을 받고 크기·SHA-256을 검사한다. 기존 파일은 덮어쓰지 않는다. **다운로드만 하며 실행·설치·단말 변경은 하지 않는다.** 서드파티 바이너리는 저장소에 재업로드하지 않고 원 배포처에서 받도록 했다.

| 파일 | 버전 | 용도 |
|---|---|---|
| `appscmd` | `0.1.0` | 휴대폰에서 실행하는 ARM 앱 관리 클라이언트와 HTTP 데몬 |
| `ostore.zip` | `1.3.0` | OStore-Solid 앱 설치 ZIP. GitHub 소스 코드 ZIP과 다름 |
| Android Platform Tools | 공식 배포본 | PC의 `adb`. [Google 다운로드](https://developer.android.com/tools/releases/platform-tools) |

최신 버전을 자동으로 따라가지 않는다. 버전을 바꿀 때는 공식 배포 파일과 해시 및 호환성을 다시 확인한다.

## appscmd 선행 조건

여기서는 [gogogoghost/appscmd](https://github.com/gogogoghost/appscmd)를 사용한다. KaiOS 공식 PC용 동명 도구와 실행 위치가 다르다.

- ADB 활성화·연결 허용. DIAG와 ADB는 별개다.
- 기기에서 `/data/local/tmp/apps-uds.sock`을 제공하는 앱 설치 브리지와 그 소켓에 접근할 권한.
- 원 프로젝트은 SELinux permissive를 선행 조건으로 안내한다. 본 저장소는 이 TCL에서 그 조건을 마련하는 성공 절차를 제공하지 않는다. Nokia용 시스템 이미지나 루팅 파일을 TCL에 적용하지 않는다.
- `appscmd daemon`은 이미 존재하는 설치 브리지에 HTTP 요청을 전달하는 기능이다. 소켓이나 설치 권한을 생성하지 않는다.

PC에서 먼저 확인한다.

```sh
adb devices
adb shell getenforce
adb shell ls -l /data/local/tmp/apps-uds.sock
```

소켓·브리지가 준비되지 않았다면 여기서 멈춘다. 바이너리만 복사해도 앱 설치가 가능한 것은 아니다.

## 브리지가 준비된 기기에서의 사용 순서

아래는 원 프로젝트의 ADB 사용 예시다. 이 단말에서 확인한 내부 메뉴 방식과 구분하며, 전체 명령이 완벽하게 동작한다고 보장하지 않는다. 외부 앱의 설치 ZIP은 먼저 단말 내부 저장소로 옮긴다. 아래 예시는 내부 저장소의 `/data/local/tmp/`를 사용한다.

```sh
adb push downloads/appscmd /data/local/tmp/appscmd
adb shell chmod 755 /data/local/tmp/appscmd
adb shell /data/local/tmp/appscmd list
```

목록 조회가 정상 동작한 뒤 OStore를 설치한다.

```sh
adb push downloads/ostore.zip /data/local/tmp/ostore.zip
adb shell /data/local/tmp/appscmd install /data/local/tmp/ostore.zip
adb shell /data/local/tmp/appscmd list
```

휴대폰에서 OStore를 실행하고, 별도 PC 터미널에서 다음을 유지한다.

```sh
adb shell /data/local/tmp/appscmd daemon
```

기본 데몬 주소는 `127.0.0.1:5431`이다. OStore를 완전히 종료했다 열고 Settings에서 appscmd 백엔드 감지 여부를 확인한다. OStore는 실행할 때 사용 가능한 설치 백엔드를 탐색한다. 이 명령은 재부팅 후 자동 실행을 등록하지 않는다.

`Unable to connect uds`는 먼저 설치 브리지 소켓·서비스·접근 권한을 확인할 상황이다. HTTP 데몬만 켜서 해결되는 문제가 아니다.

## 공개 파일 범위

공개한 것은 공통 MBN payload, 설정 텍스트, 오프라인 도구, 버전·해시 목록과 요구사항이다. 단말 EFS 백업, NV 전체 파티션, SIP/DIAG 원본, 전화번호·IMSI·IMEI·ICCID, 인증 헤더, 개인 IP, 계정 토큰은 포함하지 않는다.

공통 설정 파일은 공개 MBN 추출 결과와 바이트 일치를 확인했다. 이 검사는 공통 파일에만 적용되며, 사용자가 이후 생성하는 단말 백업까지 자동으로 검사하는 기능은 아니다.

## 원 배포처

- [VoLTE MBN 출처](https://github.com/stanislawrogasik/Pixel5-VoLTE-VoWiFi)
- [appscmd 0.1.0](https://github.com/gogogoghost/appscmd/releases/tag/0.1.0) · [사용 조건](https://github.com/gogogoghost/appscmd/blob/master/readme.md)
- [appscmd 소켓 클라이언트](https://github.com/gogogoghost/appscmd/blob/master/src/uds.rs) · [데몬](https://github.com/gogogoghost/appscmd/blob/master/src/daemon.rs)
- [OStore-Solid 1.3.0](https://github.com/gogogoghost/ostore-solid/releases/tag/1.3.0) · [설치 백엔드 설명](https://github.com/gogogoghost/ostore-solid#install-modes)
