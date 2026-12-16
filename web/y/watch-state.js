// State shared by the watch/Shorts code and pages that refer to what is playing now.
// Kept out of watch.js so pages.js does not pull the whole player page module in on Home.
export const watchState = {
  id: null, info: null, v: null,        // now playing
  vote: "",                             // its like / dislike: "likes" | "dislikes" | ""
  pl: null, plIndex: 0, plWait: false,  // playlist context (plWait, plLink, plSeq, plEnded: placeInList)
  plLink: 0, plSeq: 0, plEnded: null,
  related: [],
  lists: [], relMore: null, relSeq: 0,  // mixes, albums and playlists beside the related videos; the token of their next page
  sentMeta: false,
  lastSave: 0,
  unwatchedAt: null,
  watchedLocked: false,
  watchedSession: new Set(),
  sigId: null, sigT: 0, sigAt: 0, sigSent: false, sigOn: false,   // this viewing, for the account's recommendations
};
