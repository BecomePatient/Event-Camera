import cv2
from metavision_core.event_io import EventsIterator
from metavision_sdk_core import PeriodicFrameGenerationAlgorithm
from metavision_sdk_ui import EventLoop, BaseWindow, Window, UIAction, UIKeyEvent
import os

frame_dir = "frame_dir"
os.makedirs(frame_dir,exist_ok=True)

accumulation_time_us = 10000
max_duration_us = 20_000_000  # 5秒（微秒单位）


def parse_args():
    import argparse
    parser = argparse.ArgumentParser(description='Metavision SDK Get Started sample.',
                                     formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        '-i', '--input-event-file', dest='event_file_path',
        default=r"recording_250827_212254.raw",
        help="Path to input event file (RAW or HDF5). If not specified, the camera live stream is used.")
    parser.add_argument(
        '-o', '--output-video', dest='output_path',
        default="myoutput.avi",
        help="Path to output video file.")
    args = parser.parse_args()
    return args


def main():
    args = parse_args()

    mv_iterator = EventsIterator(input_path=args.event_file_path, delta_t=1000)
    height, width = mv_iterator.get_size()

    # 初始化 VideoWriter
    fps = 1e6 / accumulation_time_us  # 事件帧生成的“帧率”，单位 Hz
    fourcc = cv2.VideoWriter_fourcc(*'XVID')  # 或者 'mp4v'
    video_writer = cv2.VideoWriter(args.output_path, fourcc, fps, (width, height), isColor=True)

    with Window(title="Metavision SDK Get Started", width=width, height=height, mode=BaseWindow.RenderMode.BGR) as window:
        def keyboard_cb(key, scancode, action, mods):
            if action != UIAction.RELEASE:
                return
            if key == UIKeyEvent.KEY_ESCAPE or key == UIKeyEvent.KEY_Q:
                window.set_close_flag()
        window.set_keyboard_callback(keyboard_cb)

        event_frame_gen = PeriodicFrameGenerationAlgorithm(sensor_width=width, sensor_height=height,
                                                           accumulation_time_us=accumulation_time_us)
        frame_count = 0 
        def on_cd_frame_cb(ts, cd_frame):
            nonlocal frame_count
            if ts > max_duration_us:
                # 时间超过5秒就关掉窗口和循环
                window.set_close_flag()
                return
            window.show(cd_frame)
            video_writer.write(cd_frame)
            frame_path = os.path.join(frame_dir,f"frame_{frame_count:05d}.png")
            cv2.imwrite(frame_path,cd_frame)
            frame_count += 1

        event_frame_gen.set_output_callback(on_cd_frame_cb)

        for evs in mv_iterator:
            EventLoop.poll_and_dispatch()  # 把上一次积压的 UI/回调都触发掉
            event_frame_gen.process_events(evs)

            # 如果最后一个事件的时间戳超过5秒，就退出
            if evs.size > 0 and evs['t'][-1] > max_duration_us:
                break

            if window.should_close():
                break

    video_writer.release()
    print(f"前 5 秒视频已保存到 {args.output_path}")


if __name__ == "__main__":
    main()
