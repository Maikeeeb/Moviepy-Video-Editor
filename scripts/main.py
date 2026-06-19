import pygame
import pygame_gui
from newClip import newclip
from export import render
import threading
from threading import Thread
from ClipClass import Clip as c
from paths import CURRENT_VIDEOS_DIR, ensure_media_directories
from timeline import drop_target_index, import_selected_clip, reorder_clips
from ui_layout import (
    EXPORT_BUTTON_RECT,
    IMPORT_BUTTON_RECT,
    OUTPUT_LABEL_RECT,
    OUTPUT_NAME_INPUT_RECT,
    TIMELINE_BUTTON_HEIGHT,
    TIMELINE_BUTTON_Y,
    TIMELINE_LINE_Y,
    TIMELINE_START_X,
    TIMELINE_WIDTH,
    WINDOW_SIZE,
)
from ui_state import sync_export_button_state
from ui_text import timeline_label

clips = []
totalD = 0
currentlyDragging = ""


class ThreadWithReturnValue(Thread):
    def __init__(self, group=None, target=None, name=None, args=(), kwargs={}, Verbose=None):
        Thread.__init__(self, group, target, name, args, kwargs)
        self._return = None

    def run(self):
        if self._target is not None:
            self._return = self._target(*self._args, **self._kwargs)

    def join(self, *args):
        Thread.join(self, *args)
        return self._return


ensure_media_directories()

# gets the videos already in the current video file and makes clip classes for them
print("setting up clips for editing")
for file_path in CURRENT_VIDEOS_DIR.iterdir():
    if file_path.is_file():
        print(file_path.name)
        clips.append(c(str(file_path)))

# init of all the window and the background
pygame.init()
pygame.display.set_caption("Video Editor")
window_surface = pygame.display.set_mode(WINDOW_SIZE)
background = pygame.Surface(WINDOW_SIZE)
background.fill(pygame.Color("#000000"))
manager = pygame_gui.UIManager(WINDOW_SIZE)

# init for text
pygame.font.init()
myfont = pygame.font.SysFont("Comic Sans MS", 30)

# setting of the buttons in memory
import_button = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect(*IMPORT_BUTTON_RECT), text="Import", manager=manager
)

export_button = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect(*EXPORT_BUTTON_RECT), text="Export", manager=manager
)

buttons = []
button_clip_indices = []

pygame_gui.elements.UILabel(
    relative_rect=pygame.Rect(*OUTPUT_LABEL_RECT), text="Output file", manager=manager
)

box = pygame_gui.elements.ui_text_entry_line.UITextEntryLine(
    relative_rect=pygame.Rect(*OUTPUT_NAME_INPUT_RECT), manager=manager
)


def drawbuttons():
    global buttons, button_clip_indices, totalD

    sync_export_button_state(export_button, clips)
    for button in buttons:
        button.kill()
    buttons = []
    button_clip_indices = []
    totalD = 0
    for clip_index, clip in enumerate(clips):
        totalD += clip.video.duration
    durationPointerOld = 100
    durationPointerNew = 100
    for clip in clips:
        x = clip.video.duration
        durationPointerNew += (x / totalD) * 600
        print(
            durationPointerOld,
            durationPointerNew,
            x,
            x / totalD,
            clip.video.filename.split("/")[-1],
        )
        buttons.append(  # first point           # change from new point
            pygame_gui.elements.UIButton(
                relative_rect=pygame.Rect(
                    (durationPointerOld, TIMELINE_BUTTON_Y),
                    ((x / totalD) * TIMELINE_WIDTH, TIMELINE_BUTTON_HEIGHT),
                ),
                text=timeline_label(clip.video.filename),
                manager=manager,
            )
        )
        button_clip_indices.append(clip_index)
        durationPointerOld = durationPointerNew

        # pygame_gui.elements.UIButton()


drawbuttons()

is_running = True


# event handler


def event_handler(events):
    global is_running, currentlyDragging, currentlyDraggingIndex, currentlyClip
    for event in events:
        if event.type == pygame.QUIT:
            is_running = False
        if event.type == pygame.USEREVENT:
            if event.user_type == pygame_gui.UI_BUTTON_PRESSED:
                if event.ui_element == import_button:
                    print("1")
                    clipT = ThreadWithReturnValue(target=newclip)
                    print("2")
                    clipT.start()
                    print("3")
                    imported_clip = import_selected_clip(clips, clipT.join, c)
                    if imported_clip is not None:
                        print("4")
                        drawbuttons()
                elif event.ui_element == export_button:
                    clipT = threading.Thread(target=render, args=(clips, box.get_text()))
                    clipT.start()
                    # clipT.join()

            if event.user_type == pygame_gui.UI_BUTTON_PRESSED:
                if event.ui_element in buttons or event.ui_element == currentlyDragging:
                    if (
                        currentlyDragging != ""
                    ):  # finds the new position with the mouse position then moves clip
                        print("second click")
                        current = pygame.mouse.get_pos()[0]
                        print(current)
                        target_index = drop_target_index(
                            [button.rect.centerx for button in buttons],
                            button_clip_indices,
                            current,
                            len(clips),
                        )
                        reorder_clips(clips, currentlyDraggingIndex, target_index)
                        drawbuttons()
                        currentlyDragging.kill()
                        currentlyDragging = ""

                    else:
                        print("clicked")
                        currentlyDragging = event.ui_element
                        currentlyDraggingIndex = buttons.index(currentlyDragging)
                        currentlyClip = clips[currentlyDraggingIndex]
                        buttons.remove(currentlyDragging)
                        button_clip_indices.pop(currentlyDraggingIndex)
                        print(currentlyDragging, currentlyDraggingIndex)

        manager.process_events(event)


def process():
    global textsurface, currentlyDragging

    # finds out the total time and then sets up the text
    totalDuration = 0
    for video in clips:
        totalDuration += video.video.duration
    seconds = round(totalDuration % 60)
    minutes = round(totalDuration / 60)
    textsurface = myfont.render(
        str(minutes) + ":" + (str(seconds) if len(str(seconds)) == 2 else "0" + str(seconds)),
        False,
        (255, 255, 255),
    )

    # handles dragging around videos

    if currentlyDragging != "":
        currentlyDragging.set_position(
            (pygame.mouse.get_pos()[0] - 4, pygame.mouse.get_pos()[1] - 4)
        )


def drawer():
    # drawing, order from bottom to top
    window_surface.blit(background, (0, 0))
    window_surface.blit(textsurface, (700, 300))
    pygame.draw.line(
        window_surface,
        (255, 255, 255),
        (TIMELINE_START_X, TIMELINE_LINE_Y),
        (TIMELINE_START_X + TIMELINE_WIDTH, TIMELINE_LINE_Y),
        10,
    )

    manager.draw_ui(window_surface)
    pygame.display.update()


clock = pygame.time.Clock()

while is_running:
    time_delta = clock.tick(60) / 1000.0
    event_handler(pygame.event.get())
    process()
    manager.update(time_delta)
    drawer()
