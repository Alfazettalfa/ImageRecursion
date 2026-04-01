Creates a fratal like Video from the images in the Images/ Folder. Chooses an image from the folder, replaces pixels block-wise by scaled down versions of one of the other images
(s.t. the average color of the scaled down image has the same average color as the pixel block). Then the Image is zoomed in frame by frame, and the scaled down images are themselfes
decomposed into other scaled down images etc. This is only a smal ltest version in Python, the final version will be done in C++.
