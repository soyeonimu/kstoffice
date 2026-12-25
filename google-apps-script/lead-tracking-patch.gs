/**
 * 상담 폼 유입 추적 패치 — 배포된 두 Apps Script에 각각 추가
 * ─────────────────────────────────────────────
 * ① 리드 수집 스크립트 (…AKfycbxLHMOg…/exec · 시트 '리드' · '리더스 합동 법무사 - DB'에 연결)
 *    홈·연락처·푸터·플로팅·개인회생 진단 폼. doPost 안에서
 *    (1) 시트에 한 줄 추가하는 appendRow([...]) 다음 줄에:
 *            ksTrack_(sh, e);          ← sh 자리에는 그 appendRow 앞에 쓰인 시트 변수 이름
 *    (2) 알림 메일 본문(MailApp.sendEmail / GmailApp.sendEmail에 넘기는 내용) 끝에:
 *            + ksTrackMailText_(e)
 *        예) MailApp.sendEmail(to, subject, body)  →  MailApp.sendEmail(to, subject, body + ksTrackMailText_(e))
 *        예) body: body  →  body: body + ksTrackMailText_(e)
 *
 * ② 상담 게시판 스크립트 (…AKfycbzcn7…/exec · 시트 '상담문의')
 *    /inquiry/ 글쓰기. saveInquiry 안 sh.appendRow([...]) 다음 줄에:
 *        ksTrackRow_(sh, data);
 *    (게시판 목록·상세는 A~L열만 읽으므로 추적 열은 공개되지 않음)
 *
 * 공통: 아래 함수들을 스크립트 맨 아래에 붙여넣고
 *       배포 → 배포 관리 → 기존 배포 '수정' → 버전: 새 버전 → 배포
 *       (새 배포를 만들면 URL이 바뀌어 사이트 폼이 끊김)
 *
 * 동작: 헤더 행에 추적 열이 없으면 오른쪽 끝에 만들고, 방금 추가된 행에 값을 채운다.
 *       기존 열·기존 로직은 건드리지 않는다.
 */
function ksTrackData_(e) {
  var d = (e && e.parameter) || {};
  // no-cors 전송은 Content-Type이 text/plain으로 바뀌므로 타입과 무관하게 JSON 파싱을 시도
  if (!d.page && e && e.postData && e.postData.contents) {
    try { d = JSON.parse(e.postData.contents); } catch (err) {}
  }
  return d || {};
}

function ksTrack_(sheet, e) {
  ksTrackRow_(sheet, ksTrackData_(e));
}

/** 알림 메일에 붙일 유입 정보 (추적값이 없으면 빈 문자열) */
function ksTrackMailText_(e) {
  try {
    var d = ksTrackData_(e);
    if (!d.page) return '';
    var host = '';
    if (d.firstReferrer) {
      var m = String(d.firstReferrer).match(/^https?:\/\/([^\/?#]+)/i);
      host = m ? m[1] : d.firstReferrer;
    }
    var site = d.utmSource || host || '직접 방문·알 수 없음';
    var utm = [d.utmSource, d.utmMedium, d.utmCampaign, d.utmTerm, d.utmContent]
      .map(function (v) { return v || '-'; }).join(' / ');
    var lines = [
      '',
      '── 유입 정보 ──',
      '유입 사이트: ' + site,
      '검색어: ' + (d.searchKeyword || '-'),
      '처음 들어온 페이지: ' + (d.landingPage || '-'),
      '신청한 페이지: ' + (d.pageTitle || '') + ' (' + (d.page || '-') + ')',
      '직전 페이지: ' + (d.prevPage || '-'),
      '첫 방문: ' + (d.firstVisit ? Utilities.formatDate(new Date(d.firstVisit), 'Asia/Seoul', 'yyyy-MM-dd HH:mm') : '-'),
      'UTM(source/medium/campaign/term/content): ' + utm
    ];
    return '\n' + lines.join('\n');
  } catch (err) {
    console.error('ksTrackMailText_ 실패: ' + err);
    return '';
  }
}

function ksTrackRow_(sheet, d) {
  try {
    if (!d || !d.page) return; // 추적값이 없는 요청(구버전 폼 등)은 건너뜀
    var FIELDS = [
      ['page', '제출페이지'], ['pageTitle', '제출페이지제목'], ['prevPage', '직전페이지'],
      ['landingPage', '최초유입페이지'], ['firstReferrer', '최초리퍼러'], ['firstVisit', '최초방문일시'],
      ['searchKeyword', '검색어'],
      ['utmSource', 'utm_source'], ['utmMedium', 'utm_medium'], ['utmCampaign', 'utm_campaign'],
      ['utmTerm', 'utm_term'], ['utmContent', 'utm_content']
    ];
    var lastCol = Math.max(sheet.getLastColumn(), 1);
    var headers = sheet.getRange(1, 1, 1, lastCol).getValues()[0];
    var row = sheet.getLastRow();
    FIELDS.forEach(function (f) {
      var col = headers.indexOf(f[1]) + 1;
      if (!col) {
        col = headers.length + 1;
        sheet.getRange(1, col).setValue(f[1]).setFontWeight('bold');
        headers.push(f[1]);
      }
      sheet.getRange(row, col).setValue(d[f[0]] || '');
    });
  } catch (err) {
    console.error('ksTrackRow_ 실패: ' + err);
  }
}
