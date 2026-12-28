# 건물 안 방 만들기 안내

‘둘만의 새해 바다’(모바일 3D 웹 게임, three.js)의 건물 하나를 겉모습, 방, 놀거리까지 끝까지 만드는 방법이다.
두 사람은 키 1.45 m의 머리 큰 캐릭터이고, 휴대폰 세로 화면이 가장 중요하다. **방에 들어가서 할 일이 많고, 누를 때마다 방에서 무언가가 눈에 보이게 바뀌는 것**이 목표다.

## 꼭 읽을 것 (이 순서로)
1. `assets-src/blender/roomkit.py`: 방을 만드는 도구. 좌표는 게임과 같다(x 오른쪽, y 위, z 앞쪽)
2. `assets-src/blender/rooms/home.py`: 완성된 본보기 방(모델)
3. `src/areas/rooms/home.ts`: 본보기 방의 놀거리 코드
4. `src/areas/area.ts`(Area의 공개 함수), `src/areas/doing.ts`(Doing, Step), `src/ui/games.ts`(작은 놀이), `src/ui/josa.ts`
5. `src/game/area-dates.ts`: 자기 방의 놀거리 이름과 설명. **id는 여기 적힌 그대로** 쓴다. 적힌 것은 모두 만들고, 더 만들고 싶으면 id 없는 `area.bench`나 `area.add`로 넣는다(도장은 목록에 있는 것만 찍힌다)
6. 겉모습의 품질 기준: `/mnt/project-files/virtual-new-years/model-previews/`

## 만드는 파일 (자기 것만 만들고 고친다)
- `assets-src/blender/rooms/<id>.py` → `public/models/room-<id>.glb`
- `src/areas/rooms/<id>.ts` (기본 내보내기 `async (area: Area) => {...}`)
- `assets-src/blender/fronts/<id>.py` → `public/models/front-<id>.glb` (새 건물만. 표에 적음)
- 3D Builds를 쓴 것은 `assets-src/3d-builds/<id>/`에 원본
**그 밖의 파일은 고치지 않는다.** 함께 쓰는 코드(area.ts, doing.ts, games.ts, roomkit.py, items.ts, styles.css, dates 등)에 문제가 있거나 꼭 필요한 것이 있으면 자기 파일 안에서 해결하고 보고에 적는다. `public/models/manifest.json`은 변환할 때 저절로 바뀌므로 그대로 둔다. git은 쓰지 않는다. 패키지를 설치하지 않는다. 아무것도 게시하거나 보내지 않는다.

## 방 모델
- 방의 원점은 바닥 가운데, 벽은 안쪽 면만 있다(카메라가 벽 밖에서도 안을 본다). 너비 10~18 m, 깊이 8~13 m, 천장 3~6 m. 좁으면 답답하고 넓으면 허전하다.
- 고정된 것은 한 덩어리로 합쳐 빛을 굽는다(`r.lamp`, `r.panel`, `r.spot`, 창은 `wall(holes=...)`로 뚫으면 하늘빛이 들어온다). **움직이거나 나타났다 사라지는 것은 `with r.part(이름, 축)`** 으로 따로 만든다. 축(pivot)이 게임에서 노드의 원점이라서 거기를 중심으로 돈다. (압축 때문에 노드의 position에 보정이 있을 수 있으니, 옮기거나 돌릴 때는 `area.put(node, x, y, z)`처럼 묶음에 넣거나 `new Group()`에 `attach`한 뒤 묶음을 움직인다. 보이기/숨기기는 노드에 바로 해도 된다. home.ts에서 `ladle.rotation.y`처럼 제자리 회전은 그대로 된다.)
- 삼각형: 방 전체 5만 이하, 파일 500 KB 이하. 바닥, 벽, 소품이 한 재질이라 그리기 한 번이면 된다. 부분(part)은 12개 이하.
- 표면 무늬(layer): sand grass rock snow asphalt wood stone plaster shingle fabric metal concrete bark none
- 전등갓의 glow는 0.3 안팎, 화면이나 네온은 0.6~1. 전등은 방 하나에 3~7개, 합쳐서 120~300 W에서 시작해 화면을 보며 맞춘다. 어두운 방(천체투영관, 영화관, 수족관)은 전등을 약하게 하고 색 있는 빛을 쓴다.
- 유리와 물은 이 재질에 투명이 없으므로 게임 코드에서 `MeshStandardMaterial({transparent: true, ...})`를 `tune(재질, undefined, 'plain')`으로 감싸서 얹는다(world.ts의 createPool 참고). 움직이는 빛, 물결, 화면은 `ShaderMaterial`이나 `area.canvas`로 만든다. 투명한 큰 면은 2~3장까지.
- **대표 물건은 3D Builds로 만든다**: 방마다 한두 가지(예: 피아노, 회전목마의 양과 말, 투영기, 바다사자, 가마). 방법은 `assets-src/3d-builds/SPEC.md`, 본보기는 `assets-src/3d-builds/market/pd.py`. `r.built(json, looks, at, turn, scale, tris)`로 방에 놓는다. 나머지 가구는 roomkit으로 바로 만든다. 모양이 단순한 것까지 3D Builds로 하지는 않는다.
- 절대 만들지 않는 것: 무기와 그 부품, 모형, 장난감(사격 놀이도 안 된다). 상표, 로고, 실제 캐릭터, 실제 작품이나 앨범 표지의 복제, 특정 현대 건물의 복제. 그림은 스스로 지어낸 단순한 구성으로 그린다.

## 건물 겉모습 (front)
- roomkit을 그대로 쓰되 `save`에서 굽는 빛은 필요 없다. `from roomkit import Room` 뒤에 모양을 만들고, 마지막에 `propkit`의 `join`, `bake_ao`, `write_glb`, 그리고 `node scripts/optimize-model.mjs <glb> front-<id>`로 저장한다(노드 이름 `front-<id>` 하나).
- 원점은 **앞면 아래의 가운데**, 문은 (0, 0, 0), 앞이 +z, 건물은 -z로 뻗는다. 너비와 깊이는 `src/world/landmarks.ts`의 `buildings`를 넘지 않는다. 계단이나 차양은 앞으로 1 m까지.
- 삼각형 4천 이하, 100 KB 이하. 밤에 창과 간판이 빛나게 glow를 준다. 무슨 건물인지 멀리서도 알아보게 지붕과 간판 모양을 다르게 한다. 글자는 넣지 않는다.

## 놀거리 코드
- 한 방에 4~6가지, 가지마다 3~5단계. 적어도 절반은 `game`(고르기, 섞기, 때 맞추기, 그리기, 짝 맞추기, 긁기, 음 맞추기, 집게, 따라 그리기, 묻고 답하기)이 있는 단계를 하나씩 넣되, 한 방에서 같은 놀이를 두 번 넘게 쓰지 않는다. 필요하면 자기 파일 안에 새 놀이를 만들어도 된다(sheet 사용).
- `run`은 두 사람 화면에서 모두 불리므로 결과(result)만으로 정한다. `Math.random`을 쓰지 않는다. `reset`에서 모두 되돌린다.
- 매 프레임 바뀌는 것(물고기, 별, 물결, 불꽃)은 `area.onUpdate((dt, time) => ...)`. 가볍게 한다(물고기 떼는 InstancedMesh나 셰이더).
- 단계 뒤 연출이 있으면 `wait`로 다음 버튼을 늦춘다. 구도는 `view`로 정한다. eye와 look은 방 좌표이고, **두 사람의 얼굴이나 바뀌는 물건이 잘 보이게** 단계마다 바꾼다. 화면 아래 3분의 1에는 버튼과 미니맵이 있으니 중요한 것을 두지 않는다. 뒤통수만 보이는 구도는 피한다.
- 자리(places)의 y는 서면 바닥, 앉으면 앉는 면의 높이다. heading 0은 +z, π는 -z, π/2는 +x, -π/2는 -x를 본다. 두 자리는 0.7 m쯤 띄운다. 동작: idle walk sit wave reach cheer push pull throw roll release heart-left heart-right roast bow
- 손에 드는 물건(item)은 `src/game/items.ts`의 itemNames에서 고른다.
- 큰 방에는 `area.box`, `area.post`로 가구를 막고, `walk`, `cage`, `arrive`를 정한다. arrive는 문 안쪽으로 벽에서 1.4 m 이상 들어온 자리. 출입구 버튼은 저절로 생긴다.
- 화면에 보이는 말은 모두 한국어 해요체. 짧고 다정하게. 줄표(—)와 느낌표 남발, 이모지는 쓰지 않는다. 받침이 달라지는 말에는 `josa`를 쓴다.
- 소리: `area.stage.sound`의 함수(note, pour, sizzle, applause, bell, tick, whoosh, sparkle, ornament, door, clack, bigBell, play). 노래가 필요하면 `src/core/songs.ts`의 Song 형식으로 직접 지은 짧은 곡이나 저작권이 끝난 옛 노래를 쓴다.

## 확인하기
- 개발 서버는 이미 127.0.0.1:5199에 떠 있다(끄지 말 것). 고치면 저절로 반영된다.
- `cd ~/lab && timeout 110 node play.mjs ~/work/steps/room.mjs <id>` (가로), `... <id> 1` (세로), 뒤에 시각(분)과 놀거리 이름을 붙이면 그 놀거리의 단계를 끝까지 눌러 본다: `... museum 1 1200 love`. 사진은 `/root/work/shots/`, `python3 ~/lab/sheet.py <열> <너비> 이름...`이 `/root/work/sheet.jpg` 한 장으로 모은다. **sheet.jpg는 여럿이 함께 쓰므로 만든 뒤 자기 이름으로 복사해서 본다**(`cp /root/work/sheet.jpg /root/work/sheet-<id>.jpg`를 같은 명령에서).
- 단계의 `game`은 시험에서 '시험 결과'라는 글자로 넘어간다. 어떤 결과가 와도 오류가 나지 않아야 한다. 작은 놀이 창이 필요하면 `page.click('.prompt .main')`으로 직접 열어 확인하는 짧은 스크립트를 쓴다.
- 겉모습은 섬의 그 자리에서 본다: `~/work/steps/front.mjs <id>`.
- `npx tsc --noEmit`에 오류가 없어야 한다(다른 사람의 파일 오류는 무시).
- CPU는 4개를 여럿이 나눠 쓴다. 무거운 명령은 한 번에 하나, 하나에 1분 안팎.

## 순서
방 하나를 모델 → 코드 → 사진 확인(가로, 세로, 밤낮) → 고치기(두 번까지) → 겉모습으로 끝내고 다음 방으로 간다. 방 하나가 끝날 때마다 `/root/work/ROOMS-DONE.md`에 한 줄(이름, KB, 삼각형, 남은 흠)을 `>>`로 덧붙인다.
