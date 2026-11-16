import cv2
import os
from datetime import datetime as d
from customtkinter import *
from conexionBD import conexion

class Checador:  

    MODELO = "modelo.yml"
    MUESTRAS = 30
    UMBRAL = 70

    detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    