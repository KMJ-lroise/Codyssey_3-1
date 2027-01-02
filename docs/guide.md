# 실습 안내와 명령어 읽는 법

이 문서의 AWS 명령은 실행 전 안내다. 실제 성공 여부는 [실행 기록](run-log.md)에 따로 남긴다. 무료 조건과 서울 리전, IAM 콘솔 접근을 확인하기 전에는 자원을 만들지 않는다.

## 1. AWS 콘솔과 CloudShell

루트 계정의 MFA는 로그인할 때 휴대전화 등으로 한 번 더 확인하는 장치다. 설정 후 실습용 IAM 사용자를 만들고 EC2 관리, CloudShell 이용, CloudTrail 기록 조회에 필요한 권한을 부여한다. 해당 사용자로 다시 로그인하고 서울을 선택한다. 콘솔 위쪽 터미널 아이콘을 열어 실행한다.

```bash
aws sts get-caller-identity
aws configure get region
echo "$AWS_REGION"
```

첫 명령의 Account는 계정 번호, Arn은 사용자 주소다. 실습 사용자 이름을 확인한다. 두 번째는 저장된 설정이 없으면 비어 있을 수 있다. 콘솔과 마지막 출력에서 ap-northeast-2를 확인한다.

서울 EC2에서 Ubuntu 24.04 LTS, t3.micro 한 대, gp3 8 GiB와 종료 시 삭제를 선택한다. CPU 크레딧은 Standard를 검토한다. 키페어 한 개를 PEM으로 저장한다. 새 보안 그룹은 내 공인 IPv4 한 개만 SSH 22번으로 허용한다. 웹 페이지는 서버 안에서 보므로 외부 80번을 열 필요가 없다.

CloudShell에서 아래 따옴표 안의 안내 글을 실제 ID로 바꾼다. 재접속하면 변수도 다시 지정한다.

```bash
ID='인스턴스 ID'
SG='보안 그룹 ID'
VOL='볼륨 ID'
KEY='키페어 이름'
aws ec2 describe-security-groups --group-ids "$SG" --region ap-northeast-2 --query 'SecurityGroups[].IpPermissions'
aws ec2 describe-key-pairs --key-names "$KEY" --region ap-northeast-2
aws ec2 describe-volumes --volume-ids "$VOL" --region ap-northeast-2
```

첫 출력에서 tcp, 시작·끝 포트 22, 내 주소 뒤 /32를 확인한다. /32는 주소 한 개다. 다른 주소나 전체 포트를 여는 규칙도 확인한다. 나머지 두 명령은 열쇠와 디스크 정보를 보여 준다. 인스턴스 최초 생성 시각은 중지 전에 기록하고 CloudTrail과 대조한다.

## 2. Windows PowerShell

새로 내려받은 본인 소유의 개인 키 파일 하나에만 적용한다. 파일 경로와 주소는 실제 값으로 바꾼다.

```powershell
$key = "$HOME\Downloads\practice-key.pem"
$ip = "현재 공인 IPv4"
$me = whoami
icacls $key /inheritance:r /grant:r "${me}:(R)"
icacls $key
ssh -i $key "ubuntu@$ip"
```

icacls는 파일을 읽을 사람을 정하고 보여 준다. 내 계정 외에 읽을 수 있는 사용자가 남으면 접속 전에 권한을 점검한다. ssh는 키를 써서 서버에 들어간다. 최초 접속 시 서버 지문을 EC2 시스템 로그와 대조한다.

## 3. Ubuntu 서버 안

```bash
hostname
whoami
python3 --version
sudo apt update
sudo apt install -y nginx
printf '%s\n' 'Codyssey 3-1' | sudo tee /var/www/html/index.html
sudo systemctl enable --now nginx
curl -I http://localhost
```

앞 세 줄은 컴퓨터 이름, 사용자(ubuntu), 파이썬 버전(3.10 이상)을 확인한다. apt로 설치 목록을 갱신하고 Nginx를 설치한다. tee는 새 실습 서버에 페이지를 쓴다. enable --now는 바로 켜고 부팅할 때도 시작하도록 설정한다. curl -I의 200 OK는 웹 서버가 요청에 정상 응답했다는 뜻이다.

## 4. Gemini에 질문 한 번 보내기

[가격표](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.1-flash-lite)에서 Gemini 3.1 Flash-Lite의 무료 입력·출력을 확인했다. [Google AI Studio](https://aistudio.google.com/apikey)에서 본인 계정에 무료 할당량이 있고 결제 연결 없이 키를 발급할 수 있을 때만 진행한다. 결제 등록을 요구하면 멈춘다. [무료 서비스 약관](https://ai.google.dev/gemini-api/terms#unpaid-services)에 따르면 질문과 답변을 서비스 개선에 사용하거나 담당자가 검토할 수 있다. 프로그램은 공개 가능한 질문 한 문장만 보낸다.

SSH 접속 중이라면 먼저 Ubuntu에서 `exit`로 PowerShell에 돌아온다. 저장소의 README.md가 보이는 폴더에서 다음 명령으로 프로그램을 복사하고 다시 접속한다.

```powershell
scp -i $key .\src\call_once.py "ubuntu@${ip}:call_once.py"
ssh -i $key "ubuntu@$ip"
```

Ubuntu Bash에서 아래 괄호를 포함한 블록 전체를 먼저 붙여 넣고 실행한다. 입력을 기다릴 때 개인 키가 아닌 AI 서비스의 키를 붙여 넣고 Enter를 누른다. 입력 내용은 보이지 않는다.

```bash
(
  set +x
  read -rsp 'AI API key > ' AI_API_KEY </dev/tty || exit 1
  echo
  export AI_API_KEY
  if [[ -n "$AI_API_KEY" ]]; then
    echo 'AI_API_KEY set'
    python3 call_once.py
  fi
  unset AI_API_KEY
)
[[ ! -v AI_API_KEY ]] && echo 'AI_API_KEY cleared'
```

괄호는 잠시 쓸 작업 공간을 만든다. read는 입력값을 명령 기록에 직접 남기지 않고, export는 실행하는 프로그램에 값을 전달한다. 실행 중에는 메모리와 자식 프로그램 환경에 키가 있을 수 있다. unset으로 지우고 괄호를 닫으면 임시 공간도 끝난다. 키를 파일이나 시작 설정에 저장하지 않는다.

HTTP 200과 응답 본문의 candidates를 함께 확인한다. modelVersion은 모델 버전, usageMetadata는 사용량이다. 401은 인증, 403은 권한, 429는 사용 한도부터 살핀다. 통신 오류는 서버 응답을 받지 못했을 수 있다. 재시도 전에 원인을 확인한다.

```bash
history | grep -Ec '[A]I_API_KEY=.+|AIza[[:alnum:]_-]{30,}'
grep -El '[A]I_API_KEY=.+|AIza[[:alnum:]_-]{30,}' ~/.bash_history ~/.bashrc ~/.profile ~/call_once.py
```

각각 의심되는 기록의 개수와 파일 이름만 보여 준다. 일부 패턴만 찾으므로 직접 확인도 필요하다. 키를 잘못 기록했다면 먼저 폐기하고 해당 줄과 저장본을 지운다. 키나 비밀번호가 들어간 원문은 공개하지 않는다.

## 5. 보너스 실험

Ubuntu에서 첫 두 줄은 중지 전에만 실행한다. 세 번째 줄부터는 중지 전과 재접속 후에 각각 실행한다.

```bash
echo 'before stop' > ~/mission-check.txt
export MISSION_TEST=hello
cat ~/mission-check.txt
cat /proc/sys/kernel/random/boot_id
echo "${MISSION_TEST-unset}"
systemctl is-enabled nginx
systemctl is-active nginx
curl -I http://localhost
```

EC2 콘솔에서 ID와 주소, 볼륨, 키페어, 보안 그룹을 적는다. **중지**를 누르고 stopped가 된 뒤 같은 ID를 **시작**한다. 재부팅이나 종료를 선택하지 않는다. PowerShell에서 $ip를 갱신해 다시 접속한다. 파일은 디스크에 남고 부팅 ID는 바뀌는지 비교한다. 임시 변수는 SSH 창만 새로 열어도 사라질 수 있다. Nginx 자동 시작 여부와 현재 작동 여부를 구분한다.

## 6. 정리와 재조회

비교를 마치고 실습 ID를 다시 대조한다. 콘솔에서 실습 인스턴스를 종료하고 볼륨과 주소가 해제됐는지 확인한다. 실습 키페어와 보안 그룹만 삭제한다. PC에서도 해당 PEM 파일을 삭제한다. CloudShell에서 1절 변수를 다시 확인한 뒤 조회한다.

```bash
aws ec2 describe-instances --filters "Name=instance-id,Values=$ID" --query 'Reservations[].Instances[].[InstanceId,State.Name,PublicIpAddress]' --region ap-northeast-2
aws ec2 describe-volumes --filters "Name=volume-id,Values=$VOL" --query 'Volumes[].VolumeId' --region ap-northeast-2
aws ec2 describe-key-pairs --filters "Name=key-name,Values=$KEY" --query 'KeyPairs[].KeyName' --region ap-northeast-2
aws ec2 describe-security-groups --filters "Name=group-id,Values=$SG" --query 'SecurityGroups[].GroupId' --region ap-northeast-2
aws cloudtrail lookup-events --lookup-attributes "AttributeKey=ResourceName,AttributeValue=$ID" --query "Events[?EventName=='RunInstances' || EventName=='TerminateInstances'].[EventTime,Username,EventName,Resources[].ResourceName]" --region ap-northeast-2
```

종료된 서버는 한동안 terminated로 보인다. 다른 세 목록에서 빈 대괄호는 해당 조건에 맞는 항목이 없다는 뜻이다. 권한 오류는 삭제 성공으로 세지 않는다. 마지막 명령은 작업 일지에서 같은 ID의 생성과 종료를 찾는다. 바로 안 보이면 몇 분 뒤 다시 조회한다. 정리표 시각은 UTC로 맞추고 출력 원문은 그대로 둔다.
