# from paddleocr import PaddleOCR
# import cv2, os

# # init with GPU
# ocr = PaddleOCR(use_angle_cls=True, lang='en')

# img = cv2.imread('dvd_spines_cropped.jpg')
# h, w = img.shape[:2]
# pw, ph = 50, h
# os.makedirs('paddle_patches', exist_ok=True)
# results = []

# idx = 0
# for y in range(0, h, ph):
#     for x in range(0, w, pw):
#         patch = img[y:y+ph, x:x+pw]
#         fname = f'patch_{idx:04d}_{x}_{y}.png'
#         cv2.imwrite(os.path.join('paddle_patches', fname), patch)
        
#         # PaddleOCR returns [[ [x1,y1],… ], text, confidence ]
#         res = ocr.predict(patch)
#         print(res)
#         txts = [line[1][0] for line in res]
#         if txts:
#             results.append({
#                 'file': fname,
#                 'coords': (x,y,pw,ph),
#                 'text': ' '.join(txts)
#             })
#         idx += 1

# for r in results:
#     f, (x,y,pw,ph), t = r['file'], r['coords'], r['text']
#     print(f"{f} @ ({x},{y},{pw}×{ph}): {t}")


from paddleocr import PaddleOCR

ocr = PaddleOCR(
    use_doc_orientation_classify=False, 
    use_doc_unwarping=False, 
    use_textline_orientation=False) # text detection + text recognition
# ocr = PaddleOCR(use_doc_orientation_classify=True, use_doc_unwarping=True) # text image preprocessing + text detection + textline orientation classification + text recognition
# ocr = PaddleOCR(use_doc_orientation_classify=False, use_doc_unwarping=False) # text detection + textline orientation classification + text recognition
# ocr = PaddleOCR(
#     text_detection_model_name="PP-OCRv5_mobile_det",
#     text_recognition_model_name="PP-OCRv5_mobile_rec",
#     use_doc_orientation_classify=False,
#     use_doc_unwarping=False,
#     use_textline_orientation=False) # Switch to PP-OCRv5_mobile models
result = ocr.predict("./dvd_spines_cropped_rotated.jpg", text_rec_score_thresh=0.9)
for res in result:
    res.print()
    res.save_to_img("output")
    res.save_to_json("output")

print(result[0])

res_texts = res['rec_texts']
res_scores = res['rec_scores']
res_boxes = res['rec_boxes']

for text, score, boxes in zip(res_texts, res_scores, res_boxes):
    if(score > 0.9):
        print(f"Recognized text: {text} with score: {score} \nat box: [{[]}]")