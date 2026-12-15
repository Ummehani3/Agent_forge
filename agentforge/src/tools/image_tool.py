
import os
import base64
import uuid
from pathlib import Path

import httpx
from dotenv import load_dotenv
from agents import function_tool


# Project ke root folder se .env load karo
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


@function_tool
async def generate_image(prompt: str) -> str:
    """
    Generate an image from a text prompt using Cloudflare Workers AI.
    Save the generated image inside the generated_images folder.
    """

    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
    api_token = os.getenv("CLOUDFLARE_API_TOKEN")

    if not account_id or not api_token:
        return "Error: Cloudflare credentials .env file mein nahi milin."

    if not prompt.strip():
        return "Error: Please provide an image description."

    url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{account_id}/ai/run/@cf/black-forest-labs/flux-1-schnell"
    )

    headers = {
        "Authorization": f"Bearer {api_token}",
        "Content-Type": "application/json",
    }

    payload = {
        "prompt": prompt,
    }

    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                url,
                headers=headers,
                json=payload,
            )

        response.raise_for_status()
        data = response.json()

        image_base64 = data.get("result", {}).get("image")

        if not image_base64:
            return "Error: Cloudflare ne image return nahi ki."

        image_bytes = base64.b64decode(image_base64)

        output_dir = PROJECT_ROOT / "generated_images"
        output_dir.mkdir(parents=True, exist_ok=True)

        filename = f"image_{uuid.uuid4().hex[:8]}.png"
        image_path = output_dir / filename

        image_path.write_bytes(image_bytes)

        return f"Image successfully generated and saved at: {image_path}"

    except httpx.HTTPStatusError as error:
        return (
            f"Cloudflare API error ({error.response.status_code}): "
            f"{error.response.text[:500]}"
        )
    except Exception as error:
        return f"Image generation failed: {str(error)}"
