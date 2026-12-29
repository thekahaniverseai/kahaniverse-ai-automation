# Free Kaggle video-generation test

The public Wan 2.2 ZeroGPU workflow can fail when its shared daily quota is exhausted. This alternative uses the open **CogVideoX-2B** model on Kaggle's free GPU notebook runtime.

## First-time setup

1. Sign in to [Kaggle](https://www.kaggle.com/) using your own account.
2. Open the notebook file in this repository: [kaggle/kahaniverse_cogvideox_test.ipynb](https://github.com/thekahaniverseai/kahaniverse-ai-automation/blob/main/kaggle/kahaniverse_cogvideox_test.ipynb).
3. Download the notebook using the GitHub **Download raw file** option.
4. In Kaggle, create a new notebook and use **File → Import Notebook** to upload the downloaded `.ipynb` file.
5. In the notebook settings, choose **GPU T4 x2** if available (otherwise choose the available GPU). Do not add a payment method.
6. Run the cells from top to bottom. The first run downloads model weights and can take a long time.
7. Download `kahaniverse-ai-3d-test.mp4` from the Kaggle notebook's output panel.

## Important limits

- Kaggle's free GPU is quota-limited and availability can vary. A notebook session is not an always-on production server.
- This notebook makes one short test clip, not a full 2.5–3 minute story.
- The base CogVideoX-2B output is landscape and is center-cropped to 9:16. Check the result for framing and quality.
- The prompt is an initial style test. Exact KAEEL identity consistency requires the user-approved reference image and a suitable image-to-video workflow.
- Do not paste Kaggle API tokens, Google credentials, or other secrets into notebook cells or chat.

## Next automation step

After the test produces a usable MP4, connect Kaggle execution and artifact transfer to the existing GitHub/Google Drive workflow. That step requires a Kaggle account API token stored privately as a GitHub Actions secret; the token must never be committed to this repository.
