// 2026-12-26: /deals/ 허브 제거 — 여행 코드 허브는 순수 여행 전용.
// 제거된 /deals/* 경로는 Cloudflare Pages "asset retention"(최대 7일 잔존 캐시)보다
// 먼저 이 함수가 응답해 항상 404 를 돌려준다.
const BODY =
  '<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">' +
  '<meta name="viewport" content="width=device-width, initial-scale=1">' +
  '<meta name="robots" content="noindex"><title>404 | 여행 코드 허브</title></head>' +
  '<body style="font-family:system-ui,-apple-system,sans-serif;max-width:560px;margin:15vh auto;padding:0 20px;line-height:1.6;color:#222220">' +
  '<h1 style="margin:0 0 8px">404</h1>' +
  '<p style="margin:0 0 16px">요청하신 페이지를 찾을 수 없습니다.</p>' +
  '<p style="margin:0"><a href="/">여행 코드 허브 홈으로</a></p>' +
  '</body></html>';

export async function onRequest() {
  return new Response(BODY, {
    status: 404,
    headers: {
      'content-type': 'text/html; charset=utf-8',
      'cache-control': 'no-store',
      'x-robots-tag': 'noindex',
    },
  });
}
