import os
import re
from urllib.parse import urlparse, unquote, parse_qsl
import oss2


def _parse_oss_url(url: str):
    u = urlparse(url)
    scheme = (u.scheme or "").lower()
    host = (u.hostname or "")
    path = u.path.lstrip("/")
    query = dict(parse_qsl(u.query or ""))

    if scheme == "oss":
        bucket = u.netloc
        key = unquote(path)
        ep = query.get("endpoint")
        if not ep:
            raise ValueError("oss:// URL 需要以 ?endpoint=oss-<region>.aliyuncs.com 指定 endpoint")
        if not ep.startswith("http"):
            ep = "https://" + ep
        return bucket, ep, key

    if scheme in ("http", "https"):
        m = re.match(
            r"^([a-z0-9][a-z0-9\-]{1,61}[a-z0-9])\.(oss[-\.][a-z0-9\-]+\.aliyuncs\.com)$",
            host,
        )
        if m:
            bucket = m.group(1)
            endpoint = f"{scheme}://{m.group(2)}"
            key = unquote(path)
            if not key:
                raise ValueError("URL 中未包含对象 key")
            return bucket, endpoint, key
        if re.match(r"^(oss[-\.][a-z0-9\-]+\.aliyuncs\.com)$", host):
            if not path or "/" not in path:
                raise ValueError("路径样式 URL 应为 /<bucket>/<key>")
            bucket, rest = path.split("/", 1)
            key = unquote(rest)
            endpoint = f"{scheme}://{host}"
            return bucket, endpoint, key

        raise ValueError("无法从该 URL 推断 bucket/endpoint(可能是自定义域名)")

    raise ValueError(f"不支持的 URL 协议：{scheme}")


def delete_oss_object_by_url(
    url: str,
    *,
    endpoint: str | None = None,
    bucket_name: str | None = None,
    security_token: str | None = None,
    version_id: str | None = None,
    force_delete_all_versions: bool = False,
) -> dict:
    access_key_id = os.environ.get('OSS_ACCESS_KEY_ID') or ''
    access_key_secret = os.environ.get('OSS_ACCESS_KEY_SECRET') or ''


    parsed = None
    try:
        parsed = _parse_oss_url(url)
        parsed_bucket, parsed_endpoint, key = parsed
    except ValueError:
        if not (endpoint and bucket_name):
            raise  # 既解析不到，又没提供补充信息
        # 自定义域名：使用外部传入的信息；从 URL 取 key
        u = urlparse(url)
        parsed_bucket, parsed_endpoint = bucket_name, endpoint
        key = unquote(u.path.lstrip("/"))

    # 规范化 endpoint（允许传入不带协议）
    if not parsed_endpoint.startswith("http"):
        parsed_endpoint = "https://" + parsed_endpoint.lstrip("/")

    # 认证
    if security_token:
        auth = oss2.StsAuth(access_key_id, access_key_secret, security_token)
    else:
        auth = oss2.Auth(access_key_id, access_key_secret)

    bucket = oss2.Bucket(auth, parsed_endpoint, parsed_bucket)

    # 删除逻辑
    if version_id and force_delete_all_versions:
        raise ValueError("version_id 与 force_delete_all_versions 不能同时使用")

    if version_id:
        # 删除特定版本
        bucket.delete_object(key, versionid=version_id)
        return {
            "endpoint": parsed_endpoint,
            "bucket": parsed_bucket,
            "key": key,
            "deleted": True,
            "mode": "delete_specific_version",
            "version_id": version_id,
        }

    if force_delete_all_versions:
        deleted = 0
        for lv in oss2.ObjectVersionIterator(bucket, prefix=key):
            name = getattr(lv, "key", None) or getattr(lv, "name", None)
            if name != key:
                continue
            vid = getattr(lv, "versionid", None)
            bucket.delete_object(key, versionid=vid)
            deleted += 1
        if deleted == 0:
            bucket.delete_object(key)
        return {
            "endpoint": parsed_endpoint,
            "bucket": parsed_bucket,
            "key": key,
            "deleted": True,
            "mode": "force_delete_all_versions",
            "count": deleted,
        }

    bucket.delete_object(key)
    return {
        "endpoint": parsed_endpoint,
        "bucket": parsed_bucket,
        "key": key,
        "deleted": True,
        "mode": "delete_latest_or_add_delete_marker",
    }


if __name__ == "__main__":
    URL = "https://oss-lischolar-useinpicturestorage-cn-bejing.oss-cn-beijing.aliyuncs.com/docs/user_pdf/pdf_docs/report_0aa76f315ec44aad8739b5c4933763ab.pdf"

    # 基础删除
    delete_oss_object_by_url(URL)

