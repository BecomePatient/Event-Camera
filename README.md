# Event-Camera
This project demonstrates simple applications of an **Event Camera** (also known as Dynamic Vision Sensor, DVS).  

## Environment
- metavision == 4.6.2  
- python >= 3.8  

## Example 1: Motion Detection in ROI Based on Optical Flow
```bash
python flow.py -i recording_250827_212254.raw --flow-type TripletMatching -o detect
```
* Result

![Motion Detection in ROI Based on Optical Flow](./result/flow_detect_move.gif)