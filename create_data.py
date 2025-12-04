import cv2, os

# This function creates a face dataset using OpenCV
def createD():

    #Load the Haar cascade classifier for face detection
    haar_file = 'haarcascade_frontalface_default.xml'

    #Specify the path to the face dataset directory
    datasets = 'wanted_list'

    print("-"*3,"Wanted person dataset creation","-"*3)

    # prompt the user for ID.
    sub_data = input('Entet the person\'s ID: ')     

#Create the face dataset directory if it does not exist.
    path = os.path.join(datasets, sub_data)
    if not os.path.isdir(path):
        os.mkdir(path)
     #Set the width and height of the face images in the dataset   
    (width, height) = (130, 100)   


    face_cascade = cv2.CascadeClassifier(haar_file)
#Create a video capture object to access the webcam
    webcam = cv2.VideoCapture(0) 

#Initialize a counter 
    count = 1
#Start a loop to capture and save images from the webcam.
    while count < 31:

        print(count)
# capture a frame from the webcam
        (_, im) = webcam.read()

        # Convert the captured frame to grayscale.
        gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)

        #Perform the face detection on the grayscale images.
        faces = face_cascade.detectMultiScale(gray, 1.3, 4)

        #iterate over the detected faces.
        for (x,y,w,h) in faces:
            #Draw a bounding box around the detected face.
            cv2.rectangle(im,(x,y),(x+w,y+h),(255,0,0),2)
            face = gray[y:y + h, x:x + w]
            face_resize = cv2.resize(face, (width, height))

            # Save tje face image to the face dataset directory
            cv2.imwrite('%s/%s.png' % (path,count), face_resize)
        count += 1

        #show the webcam feed    
        cv2.imshow('Create_Data', im)
        #wait for a key press.
        key = cv2.waitKey(50)
        #if the 'Esc' is pressed, break out of the loop
        if key == 27:
            break
    #Release the video capture object.
    webcam.release()
    #Destroy all windows
    cv2.destroyAllWindows()
