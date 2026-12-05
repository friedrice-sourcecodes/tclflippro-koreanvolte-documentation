# 성공한 LG U+ VoLTE 구성과 착신 적용 방법

이 문서는 OpenAI Codex에서 GPT-6.1 Sol을 사용해 로그를 분석하고, 설정 파일을 검증하고, 작업 내용을 정리했다. 실제 단말 조작과 발신·문자·착신 시험은 직접 진행했다. 아래 내용은 TCL Flip Pro 한 대에서 확인한 기록이다.

검증 대상: **TCL Flip Pro 4056L / Gflip5_USCC, KaiOS 3.0, v5G5U, QM215**. 검증일: 2026-12-05 (한국 시간).

## 1. 성공 시점의 구성

기본 활성화는 [README](../README.md)의 LG U+ MBN 출처와 적용 순서를 따른다. 아래는 실제 착신 성공 시점에 유지한 구성이다. 추가 항목을 하나씩 제거한 최소 구성 시험은 하지 않았으므로 각 항목이 꼭 필요한지는 확인하지 못했다.

| 파일 | 성공 시점 상태 |
|---|---|
| `/nv/item_files/ims/ims_operation_mode` | `0b` |
| `/nv/item_files/ims/ims_sip_config` | LG U+ 1024바이트 payload |
| `/nv/item_files/ims/qp_ims_reg_config_db` | LG U+ 1024바이트 payload |
| `/nv/item_files/ims/ims_user_agent` | 순정 TCL 값 |
| `/nv/item_files/ims/IMSCodecDynamicConfig` | LG U+ 버전 2 payload |
| `/nv/item_files/ims/qp_ims_qos_precondition` | 버전 0, 1024바이트 전체 0 |
| `/nv/item_files/ims/IMSVoiceDynamicConfig` | LG U+ 버전 5 payload, 문자열 `audio` |
| `/nv/item_files/ims/IMSRTPDynamicConfig` | LG U+ 버전 0 payload |
| `/nv/item_files/ims/qp_ims_service_enablement_config` | LG U+ 버전 0 payload를 바탕으로 동작 |
| `/nv/item_files/ims/qp_ims_common_config` | LG U+ 버전 1 payload |
| `/nv/item_files/ims/IMSVideoDynamicConfig` | **단말 버전 1 파일의 `video` 문자열만 `description="AT"`로 변경** |
| `/efsprofiles/overideconfig` | 아래 오디오·DTMF 설정 |

서비스 활성화 파일은 런타임 갱신이 있었다. 관찰한 경우 적용 직후와 달리 재부팅 뒤 오프셋 8·9가 `00 00 → 02 03`이 됐다. 적용 직후 파일 해시가 계속 유지돼야 한다고 가정하지 않는다.

성공 시점 override 설정 본문:

```ini
[QIPCALL:ImsMediaProfileConfig]
*AudioProfile1 = "AMR_4_100;AMR_2_96"

[MEDIA:MediaCommon]
*DLDtmfMode = 1
```

파일명은 기기에 존재하는 철자인 `overideconfig`다. 음성 파일의 `audio`는 이 단계의 LG U+ 음성 payload 값이며, 공장 출하 파일 전체와 같다는 뜻은 아니다.

## 2. 원본 백업과 DIAG 연결

순정 다이얼러에서 `##3424#` → **Enable Diag**, Serial은 끈다. 본인 단말의 변경 대상 파일을 읽어 각각 원본 백업으로 보관한다.

이 기기에서는 USB `05c6:901b` / `05c6:903a`, interface 1, bulk IN `0x83` / OUT `0x02`에서 DIAG EFS subsystem `0x13`을 사용했다. 루팅·부트로더 언락·SPC 해제 없이 기존 파일에 접근했다. PC 환경에 따라 장치 인식이나 접근 권한을 확인해야 할 수 있다.

본 작업은 개별 EFS 파일 변경이다. MBN 전체 설치, IMEI/RF 보정값 변경, 다른 단말의 전체 NV 파티션 이식은 하지 않았다.

## 3. AT 태그 파일 생성

대상 경로:

```text
/nv/item_files/ims/IMSVideoDynamicConfig
```

검증한 원본 형식:

| 범위 | 내용 |
|---|---|
| 파일 전체 | 1024바이트 |
| 오프셋 `0x00` | 버전 `01`, 그대로 유지 |
| 오프셋 `0x01..0x80` | 128바이트 `video` 문자열 + NUL 패딩 |
| 오프셋 `0x81` 이후 | 그대로 유지 |

성공한 최종 값은 **`description="AT"`**다. 값의 큰따옴표를 포함한다. 전체 URI를 이 필드에 넣는 방식이 아니다.

```python
patched = bytearray(original)
patched[1:129] = b'description="AT"'.ljust(128, b'\0')
```

원본을 검사하고 새 파일만 생성하는 도구:

```sh
python3 tools/patch_video_tag.py IMSVideoDynamicConfig.original.bin IMSVideoDynamicConfig.AT.bin
```

[patch_video_tag.py](../tools/patch_video_tag.py)는 1024바이트·버전 1·원래 `video` 필드를 검사한다. 출력 파일이 이미 있으면 거부하고 원본은 변경하지 않는다. 단말 연결이나 쓰기는 수행하지 않는다.

**기존 영상 기능 태그 `video`가 AT로 대체된다.** 전면 카메라가 없는 기기이고 영상통화를 사용하지 않아, 이 사용 환경에서는 영상 태그를 바꿔도 지장이 없었다. 다른 모델·버전의 파일에는 같은 오프셋을 그대로 사용하지 않는다.

## 4. 적용과 읽기 검증

기존 DIAG EFS 쓰기 도구로 생성한 1024바이트 파일을 정확히 위 경로에 적용한다. 이어서 같은 파일을 다시 읽어 다음을 확인한다.

1. 다시 읽은 파일이 생성한 수정 파일과 바이트 단위로 같다.
2. 크기는 1024바이트이며 버전 바이트 `01`이 유지된다.
3. 오프셋 1부터 128바이트의 문자열 필드만 바뀌었다.
4. `IMSVoiceDynamicConfig`의 문자열은 `audio`다.

최종 적용에서는 이 검증을 통과한 뒤 재부팅했다. LG U+ 참조 영상 파일 전체는 이식하지 않았다. 참조 파일 버전은 2, 이 단말 원본은 1이었으므로 단말 원본의 해당 필드만 수정했다.

## 5. IMS 광고와 내부 앱 등록 확인

재부팅 후 DIAG를 다시 켜고, 로그 수집을 준비한 뒤 비행기 모드를 켰다 꺼 IMS를 재등록한다.

최종 확인한 내용:

- `401 → 인증 REGISTER → 200 OK`.
- REGISTER 및 인증 후 200 OK Contact에 `description="AT"` 포함.
- MMTEL ICSI와 SMS 태그 유지.
- 아래 세 내부 앱 등록 로그 확인.

```text
SCN::qpSipRegisterWithDispatcher | Enter. n_pFeatureTag = description="AT"
addAppEntry()| Entry StrId = description="AT"
CAppManager::AddedApplication - New application: description="AT"
```

내부 처리기는 다음 표현으로 생성됐다.

```text
sip:5060;type="description="AT""
```

이 표현은 내부 생성 로그다. EFS에 넣는 값은 위 URI 전체가 아니라 `description="AT"`다.

이 설정은 AT를 REGISTER에 광고하는 부분과 단말 내부 수신 앱 등록에 함께 전달했다. AT 광고만 확인하고 내부 앱 등록을 생략하지 않는다. 수집 종료 뒤에는 변경했던 진단 로그·메시지 마스크를 원래대로 복원하고 재조회해 확인했다.

## 6. 실제 착신 확인

등록을 확인한 뒤 실제로 전화를 받아 **착신 성공을 확인했다.** 성공한 통화의 전체 SIP 흐름은 따로 수집하지 않았다.

초기 활성화 후 발신과 문자도 직접 확인했다. 최종 AT 변경 후 발신·SMS 재시험, MMS, 장기 안정성, 다른 통신사와 다른 단말은 별도 미검증이다.

## 7. 복원

**공장초기화는 EFS 원복 수단으로 기대하지 않는다.** 초기 설정도 초기화 후 남았으므로, 원본 파일을 별도로 보관하고 직접 복원한다.

본인 단말에서 변경 전에 읽은 **원본 `IMSVideoDynamicConfig` 전체 파일**을 같은 경로로 복원한다. 다시 읽어 원본과 일치하는지 확인한 뒤 재부팅한다.

AT 태그 복원은 영상 설정 파일 하나의 복원이다. 기본 LG U+ IMS 설정까지 모두 되돌릴 때는 각 파일의 별도 원본이 필요하다. 초기 활성화 설정은 당시 공장초기화 후 보존을 확인했지만, 최종 AT 변경 이후의 공장초기화·펌웨어 업데이트 보존은 미검증이다.

공개 자료에는 전화번호, IMSI, IMEI, 인증 헤더, IP 및 전체 SIP/DIAG 원본을 포함하지 않는다. 기기별 전체 설정 파일 대신 본인 단말 원본에 적용하는 오프라인 변환 도구를 제공한다.
