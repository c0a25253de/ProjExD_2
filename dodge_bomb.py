import os
import random
import sys
import time
import math
import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA={
    pg.K_UP:(0,-5),
    pg.K_DOWN:(0,+5),
    pg.K_LEFT:(-5,0),
    pg.K_RIGHT:(+5,0),
}
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def gameover(screen: pg.Surface) -> None:
    """
    引数: screen（ゲーム画面のSurface）
    戻り値: なし
    着弾時に画面をブラックアウトし、泣いているこうかとんと
    「Game Over」を5秒間表示する
    """
    black_img = pg.Surface((WIDTH, HEIGHT))
    pg.draw.rect(black_img, (0, 0, 0), (0, 0, WIDTH, HEIGHT))
    black_img.set_alpha(180)

    font = pg.font.Font(None, 80)
    txt_img = font.render("Game Over", True, (255, 255, 255))
    txt_rct = txt_img.get_rect(center=(WIDTH // 2, HEIGHT // 2))

    kk_cry_img = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9)
    kk_cry_rct1 = kk_cry_img.get_rect(midright=(txt_rct.left - 20, txt_rct.centery))
    kk_cry_rct2 = kk_cry_img.get_rect(midleft=(txt_rct.right + 20, txt_rct.centery))

    black_img.blit(txt_img, txt_rct)
    black_img.blit(kk_cry_img, kk_cry_rct1)
    black_img.blit(kk_cry_img, kk_cry_rct2)
    screen.blit(black_img, [0, 0])
    pg.display.update()
    time.sleep(5)


def calc_orientation(
    org: pg.Rect,
    dst: pg.Rect,
    current_xy: tuple[float, float],
) -> tuple[float, float]:
    """
    引数:
        org: 移動元となるRect（爆弾）
        dst: 移動先となるRect（こうかとん）
        current_xy: 現在の速度ベクトル (vx, vy)
    戻り値:
        更新後の速度ベクトル (vx, vy)
    爆弾からこうかとんへ向かう方向ベクトルを計算する（距離300未満は慣性を維持）
    """
    diff_x = dst.centerx - org.centerx
    diff_y = dst.centery - org.centery
    norm = math.hypot(diff_x, diff_y)
    if norm < 300:
        return current_xy
    target_norm = math.sqrt(50)
    return diff_x / norm * target_norm, diff_y / norm * target_norm


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    引数: なし
    戻り値: (爆弾Surfaceのリスト, 加速度のリスト) のタプル
    時間経過に応じて爆弾を拡大・加速させるための10段階のリストを生成する
    """
    bb_imgs: list[pg.Surface] = []
    for r in range(1, 11):
        bb_img = pg.Surface((20 * r, 20 * r))
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)
    bb_accs: list[int] = [a for a in range(1, 11)]
    return bb_imgs, bb_accs


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数: obj_rct（こうかとんRectまたは爆弾Rect）
    戻り値: (横方向判定結果, 縦方向判定結果)（画面内: True, 画面外: False）
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False
    return yoko, tate


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    引数: なし
    戻り値: 移動量タプル (dx, dy) と回転・反転済みこうかとんSurfaceの辞書
    押下キーの合計移動量に応じてこうかとんの向きを切り替えるための辞書を生成する
    """
    base_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    flip_img = pg.transform.flip(base_img, True, False)
    kk_dict: dict[tuple[int, int], pg.Surface] = {
        (0, 0): base_img,
        (+5, 0): flip_img,
        (+5, -5): pg.transform.rotozoom(flip_img, 45, 1.0),
        (0, -5): pg.transform.rotozoom(flip_img, 90, 1.0),
        (-5, -5): pg.transform.rotozoom(base_img, -45, 1.0),
        (-5, 0): base_img,
        (-5, +5): pg.transform.rotozoom(base_img, 45, 1.0),
        (0, +5): pg.transform.rotozoom(flip_img, -90, 1.0),
        (+5, +5): pg.transform.rotozoom(flip_img, -45, 1.0),
    }
    return kk_dict


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_img = pg.Surface((20, 20))
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)
    bb_img.set_colorkey((0, 0, 0))
    bb_imgs, bb_accs = init_bb_imgs()
    kk_imgs = get_kk_imgs()
    bb_img = bb_imgs[0]
    bb_rct = bb_img.get_rect()
    bb_rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
    vx, vy = +5, +5
    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        screen.blit(bg_img, [0, 0]) 
        vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy))
        idx = min(tmr // 500, 9)
        avx = vx * bb_accs[idx]
        avy = vy * bb_accs[idx]
        bb_img = bb_imgs[idx]
        center = bb_rct.center
        bb_rct = bb_img.get_rect()
        bb_rct.center = center
        bb_rct.move_ip(avx, avy)
        yoko, tate = check_bound(bb_rct)
        if not yoko:
            vx = -vx
        if not tate:
            vy = -vy
        screen.blit(bb_img, bb_rct)
        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key,mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0]+=mv[0]
                sum_mv[1]+=mv[1]
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])
        kk_img = kk_imgs.get(tuple(sum_mv), kk_img)
        screen.blit(kk_img, kk_rct)
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
