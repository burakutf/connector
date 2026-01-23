import requests
import time
import traceback


def send_request(
    url,
    method="GET",
    headers={
        "Accept": "application/json",
        "Content-Type": "application/json",
        "User-Agent": "",
    },
    response_class=None,
    json=None,
    data=None,
    params=None,
    retries=3,
    delay=2,
    timeout=10,
    log_file="request_errors.log",
):
    """
    Hata durumunda tekrar denemeli HTTP isteği gönderir.

    Args:
        url (str): İstek yapılacak URL.
        method (str): HTTP metodu (GET, POST, PUT, DELETE, vs.).
        headers (dict): Header bilgileri.
        data (dict): POST/PUT için veri.
        params (dict): GET için sorgu parametreleri.
        retries (int): Toplam deneme sayısı.
        delay (int): Başarısız deneme sonrası bekleme süresi (saniye).
        timeout (int): İstek zaman aşımı süresi (saniye).
        log_file (str): Hata loglarının yazılacağı dosya.

    Returns:
        response objesi (başarılıysa) veya None (başarısızsa).
    """

    for attempt in range(1, retries + 1):
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                json=json,
                data=data,
                params=params,
                timeout=timeout,
            )

            response.raise_for_status()  # HTTPError tetikler (örn. 404, 500)
            if response_class is not None:
                return response_class(response)
            return response

        except requests.exceptions.RequestException as e:
            error_msg = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] "
            error_msg += f"Attempt {attempt}/{retries} failed for {url}: {str(e)}\n"
            error_msg += traceback.format_exc()

            with open(log_file, "a") as f:
                f.write(error_msg + "\n")

            if attempt < retries:
                time.sleep(delay)
            else:
                print(f"Request to {url} failed after {retries} attempts.")
                raise e
