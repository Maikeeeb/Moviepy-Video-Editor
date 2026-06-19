from moviepy.editor import *

from paths import PROJECT_ROOT, ensure_media_directories, final_video_path


def render(videos, name):
    if not videos:
        raise ValueError("Cannot export without clips")

    ensure_media_directories()
    rendered_videos = [video.render() for video in videos]
    output_path = str(final_video_path(name))
    try:
        concatenate_videoclips(rendered_videos, padding=-1).write_videofile(
            output_path, codec="h264", remove_temp=True, threads=4
        )
    # known issue: increasing threads above 4 slows rendering
    except Exception as e:
        print("You don't have a nvidia graphics card")
        concatenate_videoclips(rendered_videos, padding=-1).write_videofile(
            output_path, remove_temp=True, threads=4
        )


if __name__ == "__main__":
    from ClipClass import Clip

    # both of these work
    """final_clip = [CompositeVideoClip([VideoFileClip('../finalVideos/clip1.mp4')])]
    concatenate_videoclips(final_clip, padding=-1).write_videofile(
        "..\\finalVideos\\%s.mp4" % "name",
        remove_temp=True, threads=4)"""
    # this one to
    render([Clip("../currentVideos/40hiko0.mp4")], "hello")
