jQuery(function($){
  function loadMessages(){
    if(typeof mcChatUser === 'undefined'){return;}
    $.get(MentorConnect.rest + 'messages/' + mcChatUser, function(res){
      var list = $('#mc-messages').empty();
      res.forEach(function(m){
        var who = m.author == MentorConnect.current_user ? 'You' : 'Them';
        list.append('<div class="mc-msg"><strong>'+who+':</strong> '+m.content+'</div>');
      });
    });
  }
  $('#mc-send').on('click', function(){
    var msg = $('#mc-new-message').val();
    $.ajax({
      url: MentorConnect.rest + 'messages',
      method: 'POST',
      beforeSend: function(xhr){ xhr.setRequestHeader('X-WP-Nonce', MentorConnect.nonce); },
      data: { receiver: mcChatUser, content: msg },
      success: function(){ $('#mc-new-message').val(''); loadMessages(); }
    });
  });
  setInterval(loadMessages, 5000);

  $('#mc-update-form').on('submit', function(e){
    e.preventDefault();
    var content = $('textarea[name="mc_update_content"]').val();
    $.ajax({
      url: MentorConnect.rest + 'updates',
      method: 'POST',
      beforeSend: function(xhr){ xhr.setRequestHeader('X-WP-Nonce', MentorConnect.nonce); },
      data: { content: content },
      success: function(){ $('textarea[name="mc_update_content"]').val(''); fetchUpdates(); }
    });
  });

  function fetchUpdates(){
    $.get(MentorConnect.rest + 'updates', function(res){
      var list = $('#mc-updates-list').empty();
      res.forEach(function(u){
        list.append('<div class="mc-update" data-id="'+u.id+'"><p>'+u.author+': '+u.content+'</p><button class="mc-like" data-id="'+u.id+'">Like (<span id="mc-like-count-'+u.id+'">'+u.likes+'</span>)</button></div>');
      });
    });
  }
  fetchUpdates();

  $(document).on('click', '.mc-like', function(){
    var id = $(this).data('id');
    $.ajax({
      url: MentorConnect.rest + 'like/' + id,
      method: 'POST',
      beforeSend: function(xhr){ xhr.setRequestHeader('X-WP-Nonce', MentorConnect.nonce); },
      success: function(res){ $('#mc-like-count-'+id).text(res.likes); }
    });
  });
});
