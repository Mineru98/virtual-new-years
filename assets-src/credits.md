# 자료의 출처

## 외부 자료

표면 그림(`public/models/surfaces.webp`)의 일부는 [virtual-christmas](https://github.com/Mineru98/virtual-christmas)의 모델에 들어 있던 질감에서 가져왔습니다. 원본은 모두 CC0 1.0입니다.

| 표면 | 원본 | 제작 | 출처 |
| --- | --- | --- | --- |
| 눈 | Snow010A, Snow005 | ambientCG | https://ambientcg.com/a/Snow010A, https://ambientcg.com/a/Snow005 |
| 나무 | Planks023A | ambientCG | https://ambientcg.com/a/Planks023A |
| 돌 | japanese_stone_wall | Poly Haven, Rico Cilliers, Charlotte Baglioni, Dario Barresi | https://polyhaven.com/a/japanese_stone_wall |
| 벽 | Plaster001 | ambientCG | https://ambientcg.com/a/Plaster001 |
| 지붕 | roof_slates_02 | Poly Haven, Rob Tuytel | https://polyhaven.com/a/roof_slates_02 |
| 천 | Fabric036 | ambientCG | https://ambientcg.com/a/Fabric036 |
| 금속 | Metal038 | ambientCG | https://ambientcg.com/a/Metal038 |

글꼴은 Google Fonts의 Gowun Batang, Gowun Dodum, Nanum Pen Script(SIL Open Font License 1.1)입니다.

## 직접 만든 자료

- **두 캐릭터와 등불, 마시멜로 같은 작은 소품:** virtual-christmas에서 만든 모델을 그대로 씁니다.
- **3D Builds로 설계한 모델:** 자동차, 종각과 종, 관람차, 열기구, 등대, 천문대와 망원경, 한옥, 시장 수레, 상차림, 노천탕, 양과 울타리, 연, 얼음 성, 정자, 비행기와 여객선, 해안 열차, 케이블카, 유람선, 다른 나라의 큰 건물 등. 설계 파일은 `assets-src/3d-builds`에 있고, 색과 가려짐을 입히고 줄이는 일은 `assets-src/blender`의 스크립트가 합니다.
- **Blender 스크립트로 만든 모델:** 건물 안 16곳과 그 안의 가구. `assets-src/blender/rooms`에 있습니다.
- **코드로 만든 것:** 다른 나라의 거리와 소품, 섬의 달집과 빛 정원과 돌담길, 땅, 도로, 바다, 하늘, 구름, 별, 풀, 나무, 산, 얼음, 불, 불꽃, 등불의 빛, 모래와 풀밭과 바위와 아스팔트 같은 나머지 표면 그림.
- **소리:** 모두 WebAudio로 합성합니다. 음악은 저작권이 끝난 민요 올드 랭 사인과 새로 쓴 두 곡입니다.
- **데이트 코스:** 코스마다 알아본 곳의 주소가 수첩에 함께 들어 있습니다.
