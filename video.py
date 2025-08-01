import cv2

rtsp_url = "rtsp://admin:AiCRI2o24@192.168.6.248:554/cam/realmonitor?channel=1&subtype=00"
cap = cv2.VideoCapture(rtsp_url)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break
    cv2.imshow('RTSP Stream', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
