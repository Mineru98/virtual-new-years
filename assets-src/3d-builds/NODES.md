# 모델의 노드와 좌표 (glTF, m, 앞이 +Z)
이름 있는 노드의 위치와 크기에는 양자화 보정이 들어 있으므로 Group에 넣어서 옮긴다.

- lighthouse: lighthouse > lighthouse-glass, lighthouse-lamp(0, 11.96, 0, Y축 회전). 기단 y=0.90, 계단 z 2.93~4.15, 갤러리 바닥 y=10.48, 반지름 2.02
- belfry: belfry > bell(0, 3.54, 0), striker(2.10, 3.74, 0). 바닥 y=0.90 (8.5x8.5), 앞 계단 x ±1.18, z 4.35~5.59. 기둥은 ±1.3, ±2.95 줄. 치는 자리 x=0.776, y=1.95. 당목은 x -0.32 옮기면 닿는다. 미는 자리 (2.3~2.9, 0.90, ±0.55)
- ferris: ferris-stand, ferris-wheel(0, 14, 0, Z축) > ferris-lights, ferris-gondola(0, 2.8, 0). 다는 반지름 11.2, 30° 간격, x=-11.2 sin, y=14+11.2 cos. 자리 (±0.33, -1.86, -0.36), 바닥 -2.30. 승강장 y=0.25 (x ±3.9, z ±1.65)
- balloon: envelope, basket, flame(0, 2.43, 0). 바구니 바닥 0.08, 자리 (±0.4, 0.08, 0), 테두리 1.16
- observatory: observatory(지름 7, 데크 y=0.45 x ±2.6 z 3.4~6.05), telescope-base > telescope-tube(0, 1.40, 0, X축, 음수면 올라감). 접안부 (0, 0.13, -0.84)
- hanok: cafe 자리 (±0.35, 0.50, 2.68), 기단 y=0.20 (z 3.35까지), 현판 (0, 2.68, 2.81) 1.44x0.34. home 자리 (±0.35, 0.50, 2.02), 굴뚝 (4.95, 2.52, -0.55), 벽 x ±3.4 z ±1.55. gate 통로 x ±1.08, 담 중심 x ±3.6. wall 4.0 x축. lantern-post 등 (0.42, 2.03, 0)
- market: stall-bun 2.43x1.29 간판 (0, 0.53, 0.415) 1.04x0.26, stall-soup 2.52x1.6 냄비 (-0.60, 1.0, 0.02) 간판 (0, 0.48, 0.455) 1.24x0.28, string-lights 5 m, bench 자리 (±0.35, 0.42, 0.03), lamp-post 등 y 3.27, signpost 판 (0.16, 1.92, 0.094) (-0.16, 1.68, 0.094) (0.16, 1.44, 0.07) 0.68x0.19, mailbox 투입구 (0, 0.865, 0.226)
- table: soban 지름 0.9, 상 0.302, 둘이 +Z 쪽에 앉음. yut-mat 말판 중심 (0, 0.027, -0.40), 칸은 table/yut-spots.json, 던지는 자리 (0, 0.02, 0.35). tea-table 의자 (±0.62, 0.43, 0) 마주 봄. bowl, bun, skewer
- spa: onsen 물 2.6x1.8 (0, 0.18, 0), 자리 (±0.35, 0.42, -1.05) +Z를 봄, 물줄기 (-1.10, 0.545, 0.02). snow-lantern 불 (0, 0.82, 0). brazier 석쇠 y 0.45
- farm: sheep-head(0, 0.595, 0.325), sheep-leg (±0.118, 0.332, 0.185), (±0.118, 0.332, -0.215). fence 2.4 m, hay, kite(0.96x0.90, 꼬리 (0, -0.525, 0)), reel
- abroad: gate 기둥 x ±1.60, fortune-rack, ice-palace 통로 x ±1.33 z ±2.8, ice-block 자리 (±0.30, 0.43, 0.05), blossom-tree 가지 끝 abroad/blossom.json, gazebo 바닥 y 0.25 반지름 2.92 (±Z 두 칸만 열림), grape-table 윗면 0.84
