import { Vector3 } from 'three';
import { letterReader, letterWriter } from '../ui/sheets';
import { flatDistance, type Activity, type Prompt, type Stage } from './activity';

const REACH = 1.9;

/** 편지를 써서 우체통에 넣으면 상대의 우편함에 도착한다. 상대가 없을 때 쓴 편지는 다음에 만났을 때 전달된다. */
export class Letters implements Activity {
  private draft = '';
  private readonly at: Vector3;

  constructor(private readonly stage: Stage) {
    this.at = stage.world.landmarks.at('mailbox', 0, 1.75, 0);
    stage.sync.events.on('letters', () => {
      stage.sound.sparkle();
      stage.say(`${stage.partnerName} 님의 편지가 도착했어요. 메뉴의 편지에서 읽을 수 있어요.`);
    });
  }

  get unread(): boolean {
    return this.stage.sync.firstUnread >= 0;
  }

  prompts(player: Vector3): Prompt[] {
    const distance = flatDistance(player, this.at);
    if (distance > REACH) return [];
    return [{ label: this.unread ? '도착한 편지 읽기' : '우체통에 편지 넣기', at: this.at, distance, act: () => this.openBox() }];
  }

  /** 읽지 않은 편지가 있으면 먼저 읽고, 없으면 쓴다. */
  openBox(): void {
    if (this.unread) this.read();
    else this.write();
  }

  private read(): void {
    const { sync, partnerName } = this.stage;
    const { letters, firstUnread } = sync;
    this.stage.open((close) =>
      letterReader({
        name: partnerName,
        letters,
        start: firstUnread >= 0 ? firstUnread : letters.length - 1,
        onShow: (letter) => sync.markRead(letter),
        onReply: () => {
          close();
          this.write();
        },
        onClose: close,
      }),
    );
  }

  private write(): void {
    const { stage } = this;
    const past = stage.sync.letters.length > 0;
    stage.open((close) =>
      letterWriter({
        name: stage.partnerName,
        draft: this.draft,
        onSend: (text) => {
          this.draft = '';
          close();
          stage.sync.writeLetter(text);
          stage.sound.ornament();
          stage.stamp('letter');
          stage.say(stage.partner?.real ? '편지를 우체통에 넣었어요.' : '편지를 우체통에 넣었어요. 상대가 들어오면 전달돼요.');
        },
        onPast: past
          ? (draft) => {
              this.draft = draft;
              close();
              this.read();
            }
          : null,
        onClose: (draft) => {
          this.draft = draft;
          close();
        },
      }),
    );
  }

  update(): void {}
}
