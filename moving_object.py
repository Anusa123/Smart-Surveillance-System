import cv2, time, imutils, winsound, smtplib
from email.message import EmailMessage

def moving_Obj():
     # Capture video from webcam
    cam = cv2.VideoCapture(0)
    # Wait for the camera to warm up
    time.sleep(1)
    # Initialize the first frame
    firstFrame = None

    # Set a threshold area for detecting moving objects
    area = 500

# Set up the email sender

    sender = 'grunttieanusa@gmail.com'
    receiver = 'donaldanusa@gmail.com'
    smtp_server = 'smtp.office365.com'
    smtp_port = 587

    while True:
        # Read the next frame from the camera
        _,img = cam.read()
        text = "Normal"

        # Resize the frame
        img = imutils.resize(img, width=500)

        # Convert the frame to grayscale
        grayImg = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        # Apply Gaussian blur to the grayscale image
        gaussianImg = cv2.GaussianBlur(grayImg, (21, 21), 0)
        
        # If the first frame is not initialized, initialize it
        if firstFrame is None:
                firstFrame = gaussianImg
                continue
        
        # Calculate the absolute difference between the current frame and the first frame
        imgDiff = cv2.absdiff(firstFrame, gaussianImg)
        
        # Threshold the image difference
        threshImg = cv2.threshold(imgDiff, 25, 255, cv2.THRESH_BINARY)[1]
        
        # Dilate the thresholded image
        threshImg = cv2.dilate(threshImg, None, iterations=2)
        
        # Find contours in the thresholded image
        cnts = cv2.findContours(threshImg.copy(), cv2.RETR_EXTERNAL,
                cv2.CHAIN_APPROX_SIMPLE)
        cnts = imutils.grab_contours(cnts)
        
        # Iterate over the contour
        for c in cnts:
                # If the contour area is less than the threshold area, skip it
                if cv2.contourArea(c) < area:
                        continue
                #Calculate the bounding rectangle for the contour
                (x, y, w, h) = cv2.boundingRect(c)

                # Draw a rectangle around the moving object
                cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
                winsound.Beep(1000,1000)
                 
                text = "Moving Object detected"
    # Display the text
        cv2.putText(img, text, (10, 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
        
        # Send an email if a moving object is detected
        send_email(sender, receiver, smtp_server, smtp_port, 'Moving Object Detected', 'A moving object has been detected in your video feed.')

        # Display the camera feed
        cv2.imshow("cameraFeed",img)
        key = cv2.waitKey(1) & 0xFF
        
         # If the 'q' key is pressed, break the loop
        if key == ord("q"):
            break

    cam.release()
    cv2.destroyAllWindows()

def send_email(sender, receiver, smtp_server, smtp_port, subject, body):
    msg = EmailMessage()
    msg.set_content(body)
    msg['Subject'] = subject
    msg['From'] = sender
    msg['To'] = receiver

    server = smtplib.SMTP(smtp_server, smtp_port)
    server.starttls()
    server.login(sender, 'Grunttie1')
    server.send_message(msg)
    server.quit() 