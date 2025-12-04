# import the necessary packages
import numpy as np
import imutils,datetime,time
import cv2,os,winsound, smtplib
from email.message import EmailMessage


# Define a function to start surveillance.
def surv():
    """
    Starts surveillance for dangerous objects and people.

    Returns:
        None
    """

# Set the confidence threshold for YOLO object detection.
    conf=0.5

 # Set the threshold for NMS (non-maximum suppression).
    thresh=0.3

# Set the path to the YOLO COCO model and weights.
    yoloDir = "yolo-coco"
    # load the COCO class labels our YOLO model was trained on
    labelsPath = os.path.sep.join([yoloDir, "coco.names"])
    LABELS = open(labelsPath).read().strip().split("\n")

    # initialize a list of colors to represent each possible class label
    np.random.seed(42)
    COLORS = np.random.randint(0, 255, size=(len(LABELS), 3),
            dtype="uint8")

    # derive the paths to the YOLO weights and model configuration
    weightsPath = os.path.sep.join([yoloDir, "yolov3.weights"])
    configPath = os.path.sep.join([yoloDir, "yolov3.cfg"])

    # load our YOLO object detector trained on COCO dataset (80 classes)
    # and determine only the *output* layer names that we need from YOLO
    # print("[INFO] loading YOLO from disk...")
    net = cv2.dnn.readNetFromDarknet(configPath, weightsPath)
    ln = net.getLayerNames()
    ln = [ln[i - 1] for i in net.getUnconnectedOutLayers()]

    size = 4
    haar_file = 'haarcascade_frontalface_default.xml'
    datasets = 'wanted_list'    

    # Initialize an empty list to store image paths and corresponding labels for each
    # Initialize a dictionary to map labels to name
    # Initialize a counter for assigning unique IDs to each person
    (images, labels, names, id) = ([], [], {}, 0)
    
    # Walk through the directories and subdirectories of the dataset folder
    for (subdirs, dirs, files) in os.walk(datasets):
        
        # For each subdirectory(representing a person)
        for subdir in dirs:
            names[id] = subdir #Add the person's name to the dictionary with the corresponding ID
            subjectpath = os.path.join(datasets, subdir) # Construct the path to the person's directory
            
            # For each image file in the person's directory
            for filename in os.listdir(subjectpath):
                path = subjectpath + '/' + filename # Construct the path to the image file
                label = id # Assign the person's ID as the label for the image
                images.append(cv2.imread(path, 0))
                labels.append(int(label))
                
            id += 1 # Increment the ID counter for the next person
    
    # Set the desired image width and height for facial recognition training
    (width, height) = (130, 100)

# Convert the images and labels lists to NumPy arrays
    (images, labels) = [np.array(lis) for lis in [images, labels]]

    # Create a facial recognition model using the LBPH (Local Binary Patterns Histogram) method
    model = cv2.face.LBPHFaceRecognizer_create()
    
    # Train the facial recognition model using the images and labels
    model.train(images, labels)

# Create a face cascade classifier for detecting faces in real-time
    face_cascade = cv2.CascadeClassifier(haar_file)

# Define a list of dangerous object classes to detect
    DANGEROUS_OBJECTS = ['gun', 'knife', 'explosives', 'chemicals', 'poisons', 'radioactive materials']

    # Create a new folder to store the recognized faces
    recognized_faces_folder = 'recognized_faces'
    if not os.path.exists(recognized_faces_folder):
        os.makedirs(recognized_faces_folder)

# Open the webcam video capture device
    vs = cv2.VideoCapture(0)

    # Initialize a video writer object for recording the output video (optional)
    writer = None
    (W, H) = (None, None)
    total=2

    # Set up the email sender
    sender = 'grunttieanusa@gmail.com'
    receiver = 'donaldanusa@gmail.com'
    smtp_server = 'smtp.office365.com'
    smtp_port = 587


# Start the main loop for processing video frames
    while True:
            _, frame = vs.read()  # read the frame from camera
            frame = imutils.resize(frame, width=500)  # resize for display in ouput
            
            # If the frame dimensions are not yet determined, initialize them
            if W is None or H is None:
                    (H, W) = frame.shape[:2]
            
            # Prepare the frame for object detection using YOLO
            blob = cv2.dnn.blobFromImage(frame, 1 / 255.0, (416, 416), swapRB=True, crop=False)
            net.setInput(blob)
            
            #Start the timer for object detection
            start = time.time()

            # Run YOLO object detection on the frame
            layerOutputs = net.forward(ln)

            # End the timer and calculate the processing time
            end = time.time()
            
            # Convert the frame from color to grayscale for face detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # Detect faces in the grayscale frame using the Haar cascade classifier
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            
            # Iterate over each detected face
            for (x,y,w,h) in faces:

                # Get the current time and date
                now = datetime.datetime.now()

                face = gray[y:y + h, x:x + w]
                face_resize = cv2.resize(face, (width, height))

                # Predict the identity of the person in the face region using the trained facial recognition model
                prediction = model.predict(face_resize)
                    
                # Check if the prediction confidence is high enough (less than 800)
                if prediction[1]<800:
                    cv2.putText(frame,'%s - %.0f' % (names[prediction[0]],prediction[1]),(x-10, y-10), cv2.FONT_HERSHEY_PLAIN,1,(0, 255, 0))
                     
                # Draw a red rectangle around the dangerous object
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)

                #Play an alarm sound
                    winsound.Beep(1000,1000)

# Send an email if a suspect is recognised
                msg = 'Suspect found. ID: '+ str(names[prediction[0]])
                send_email(sender, receiver, smtp_server, smtp_port, 'Wanted person recognised', msg)

                # Create a filename for the recognized face image
                filename = f'{recognized_faces_folder}/{names[prediction[0]]}_{now.strftime("%Y_%m_%d_%H_%M_%S")}.jpg'

                # Save the recognized face image to the new folder
                cv2.imwrite(filename, face)


            # initialize our lists of detected bounding boxes, confidences,
            # and class IDs, respectively
            boxes = []
            confidences = []
            classIDs = []

            # loop over each of the layer outputs
            for output in layerOutputs:
                    # loop over each of the detections
                    for detection in output:
                            # extract the class ID and confidence (i.e., probability)
                            # of the current object detection
                            scores = detection[5:]
                            classID = np.argmax(scores)
                            confidence = scores[classID]
                            if confidence > conf:                        
                                    box = detection[0:4] * np.array([W, H, W, H])
                                    (centerX, centerY, width, height) = box.astype("int")
                                    x = int(centerX - (width / 2))
                                    y = int(centerY - (height / 2))

                                    boxes.append([x, y, int(width), int(height)])
                                    confidences.append(float(confidence))
                                    classIDs.append(classID)

            idxs = cv2.dnn.NMSBoxes(boxes, confidences, conf,
                    thresh)

            if len(idxs) > 0:
                    # loop over the indexes we are keeping
                    for i in idxs.flatten():
                            # extract the bounding box coordinates
                        (x, y) = (boxes[i][0], boxes[i][1])
                        (w, h) = (boxes[i][2], boxes[i][3])
                            
                             # Check if the object is dangerous
                        if LABELS[classIDs[i]] in DANGEROUS_OBJECTS:

    #         Draw a red rectangle around the dangerous object
                            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)

    #         Play an alarm sound
                            winsound.Beep(1000,1000)
                         
                        else:
                            # draw a bounding box rectangle and label on the frame
                            color = [int(c) for c in COLORS[classIDs[i]]]
                            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
                            text = "{}: {:.4f}".format(LABELS[classIDs[i]],
                                    confidences[i])
                            cv2.putText(frame, text, (x, y - 5),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

            cv2.imshow("Frame", frame)
            key = cv2.waitKey(10) & 0xFF
            if key == ord("q"):
                    break

    # release the file pointers
    print("[INFO] cleaning up...")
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
    
    