// Stub para endpoints de sessao/analytics (GET ou POST): responde {} e mantem o console limpo
module.exports = (req, res) => {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.status(200).json({});
};
