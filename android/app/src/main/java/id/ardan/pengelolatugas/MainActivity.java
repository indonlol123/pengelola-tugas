package id.ardan.pengelolatugas;
import android.app.*;
import android.graphics.Color;
import android.os.Bundle;
import android.text.InputType;
import android.view.Gravity;
import android.widget.*;
import org.json.*;

public class MainActivity extends Activity {
    Ui ui; JSONArray data=new JSONArray(); String filter="Semua";
    protected void onCreate(Bundle b){super.onCreate(b);ui=new Ui(this,Color.rgb(21,128,61));
      getWindow().setStatusBarColor(ui.bg);getWindow().setNavigationBarColor(ui.bg);load();render();}
    void load(){try{data=new JSONArray(getSharedPreferences("data",MODE_PRIVATE).getString("items","[]"));}catch(Exception e){data=new JSONArray();}}
    void save(){getSharedPreferences("data",MODE_PRIVATE).edit().putString("items",data.toString()).apply();}
    void render(){LinearLayout c=ui.column();ui.header(c,"✓","Tugas","Fokus pada yang belum selesai");
      int done=0;for(int i=0;i<data.length();i++)if(data.optJSONObject(i).optBoolean("done"))done++;
      ui.summary(c,"Progres",done+" dari "+data.length(),data.length()==0?"Belum ada tugas":(data.length()-done)+" tugas aktif");
      LinearLayout chips=ui.row();for(String f:new String[]{"Semua","Aktif","Selesai"}){
        Button b=f.equals(filter)?ui.primary(f):ui.secondary(f);b.setOnClickListener(v->{filter=f;render();});
        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(0,ui.dp(44),1);p.setMargins(0,0,ui.dp(8),0);chips.addView(b,p);}
      ui.add(c,chips);ui.space(c,16);int shown=0;
      for(int i=0;i<data.length();i++){JSONObject o=data.optJSONObject(i);boolean isDone=o.optBoolean("done");
        if(filter.equals("Aktif")&&isDone)continue;if(filter.equals("Selesai")&&!isDone)continue;shown++;
        LinearLayout row=ui.row();row.setBackground(ui.outlined(ui.surface,16));row.setPadding(ui.dp(10),ui.dp(8),ui.dp(14),ui.dp(8));
        CheckBox check=new CheckBox(this);check.setChecked(isDone);check.setButtonTintList(android.content.res.ColorStateList.valueOf(ui.accent));
        final int idx=i;check.setOnCheckedChangeListener((v,checked)->{try{data.getJSONObject(idx).put("done",checked);}catch(Exception ignored){}save();render();});
        row.addView(check,new LinearLayout.LayoutParams(ui.dp(48),ui.dp(48)));
        LinearLayout words=ui.column();TextView title=ui.text(o.optString("title"),15,isDone?ui.muted:ui.ink,true);
        if(isDone)title.setPaintFlags(title.getPaintFlags()|android.graphics.Paint.STRIKE_THRU_TEXT_FLAG);words.addView(title);
        String meta=o.optString("priority","Biasa");if(!o.optString("due").isEmpty())meta+=" · "+o.optString("due");
        words.addView(ui.text(meta,13,ui.muted,false));row.addView(words,new LinearLayout.LayoutParams(0,-2,1));
        row.setOnLongClickListener(v->{confirmDelete(idx);return true;});ui.add(c,row,8);}
      if(shown==0)ui.add(c,ui.empty("Tidak ada tugas di sini",filter.equals("Selesai")?"Tugas selesai akan muncul di sini.":"Tekan Tambah untuk membuat tugas."));
      Button fab=ui.fab("Tambah tugas");fab.setOnClickListener(v->addDialog());setContentView(ui.screen(c,fab));}
    void addDialog(){LinearLayout f=ui.column();f.setPadding(ui.dp(20),ui.dp(8),ui.dp(20),0);
      EditText title=ui.input("Nama tugas",InputType.TYPE_CLASS_TEXT|InputType.TYPE_TEXT_FLAG_CAP_SENTENCES);
      EditText due=ui.input("Tenggat, mis. Besok 09.00",InputType.TYPE_CLASS_TEXT);
      Spinner priority=new Spinner(this);priority.setAdapter(new ArrayAdapter<>(this,android.R.layout.simple_spinner_dropdown_item,
        new String[]{"Biasa","Penting","Mendesak"}));priority.setBackground(ui.shape(ui.surface2,12));priority.setPadding(ui.dp(12),0,ui.dp(12),0);
      f.addView(title);ui.space(f,10);f.addView(due);ui.space(f,10);f.addView(priority,new LinearLayout.LayoutParams(-1,ui.dp(52)));
      new AlertDialog.Builder(this).setTitle("Tugas baru").setView(f).setNegativeButton("Batal",null)
        .setPositiveButton("Simpan",(d,w)->{if(title.getText().toString().trim().isEmpty()){ui.toast("Nama tugas belum diisi");return;}
          try{JSONObject o=new JSONObject();o.put("title",title.getText().toString().trim());o.put("due",due.getText().toString().trim());
            o.put("priority",priority.getSelectedItem().toString());o.put("done",false);data.put(o);save();render();}catch(Exception ignored){}}).show();}
    void confirmDelete(int i){new AlertDialog.Builder(this).setTitle("Hapus tugas?")
      .setMessage(data.optJSONObject(i).optString("title")).setNegativeButton("Batal",null)
      .setPositiveButton("Hapus",(d,w)->{data.remove(i);save();render();}).show();}
}
