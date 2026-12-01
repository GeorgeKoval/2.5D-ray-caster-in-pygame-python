# 2.5D-ray-caster-in-pygame-python
A simple 2.5D ray caster with billboards (images that follow your camera's position) allowing to make multiplayer easily.

## Requirements:
* pygame
* math
* random


## Code and what it does:
  ### main.py:
  * The renderer - draws the walls and the billboards
  * The controller - allows the character to move with WASD, up/down arrows and rotate the view with left/right arrows or with mouse if you set the variable MOUSE to True

  ### maze.py:
  * The maze generator - generates a random maze with controllable values like maze size and maze scale

  ### test.py:
  * The controller -  creates a small window if focused will listen to WASD to change the coordinates of the second player

  ### test.txt:
  * The storage -  allows **test.py** to write 2nd player coordinates onto it and allows **main.py** to read the 2nd player coordinates to move the bildboard

![Screenshot of how it looks](image.png)
